"""Test providers behavior.

Run these cases with python -m pytest tests/test_providers.py.

Class:
    None.

Method:
    test_missing_faker_affects_only_sample_generation(monkeypatch) (None): Verify that missing faker affects only sample generation.
    test_only_concrete_llms_can_be_selected(name) (None): Verify that only concrete llms can be selected.
    test_llm_registry_covers_service_names_and_legacy_aliases() (None): Verify that llm registry covers service names and legacy aliases.
    completion(text) (dict): Return completion.
    mocked_llm(payload) (Any): Return mocked llm.
    test_invalid_provider_reply_uses_next_provider(provider, payload) (None): Verify that invalid provider reply uses next provider.
    test_fallback_validates_text_only_clients_before_returning() (None): Verify that fallback validates text only clients before returning.
    test_prefilled_data_cannot_skip_validation() (None): Verify that prefilled data cannot skip validation.
    test_herogpu_accepts_bare_results_only_for_task_models() (None): Verify that herogpu accepts bare results only for task models.
    test_service_enforces_schema_and_reports_exhausted_fallback() (None): Verify that service enforces schema and reports exhausted fallback.
    test_remote_schema_references_are_never_retrieved() (None): Verify that remote schema references are never retrieved.
    test_recovery_requires_unique_matching_order(items, expected) (None): Verify that recovery requires unique matching order.
    test_created_order_validates_payment_details(body, expected) (None): Verify that created order validates payment details.
    test_checkout_requires_valid_confirmation(response, expected) (None): Verify that checkout requires valid confirmation.
    test_paid_session_must_match_requested_id_and_optional_totals() (None): Verify that paid session must match requested id and optional totals.

Var:
    TITLE_SCHEMA (dict): Named value for title schema.
    ORDER (dict): Named value for order.
    SESSION (dict): Named value for session.

Example:
    None.
"""

import httpx
import pytest
import sys
from unittest.mock import AsyncMock

from constants.llm import LLMProvider
from dtos.service.llm import GenerateTextServiceInputDTO
from factories.llm import LLMFactory
from factories.utility import UtilityFactory
from services.llm.openai import OpenAIClientService
from utilities.faker import FakerUtility
from utilities.llm import (
    ClaudeLLMUtility,
    FallbackLLMUtility,
    GeminiLLMUtility,
    HeroGPULLMUtility,
    ILLMUtility,
    LLMException,
    LLMResponse,
    OpenAILLMUtility,
    VercelGatewayLLMUtility,
)
from utilities.payments import RazorpayGatewayUtility, StripeGatewayUtility


def test_missing_faker_affects_only_sample_generation(monkeypatch):
    """Verify that missing faker affects only sample generation.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setitem(sys.modules, "faker", None)
    assert UtilityFactory().get_llm("openai", api_key="test")
    with pytest.raises(RuntimeError, match="faker extra"):
        FakerUtility()


@pytest.mark.parametrize("name", ["stripe", "s3", "razorpay", "fallback", "unknown"])
def test_only_concrete_llms_can_be_selected(name):
    """Verify that only concrete llms can be selected.

    Args:
        name (Any): Name that identifies the requested item.

    Returns:
        None.

    Raises:
        None.
    """
    with pytest.raises(ValueError, match="no LLM provider"):
        UtilityFactory().get_llm(name, api_key="test")


def test_llm_registry_covers_service_names_and_legacy_aliases():
    """Verify that llm registry covers service names and legacy aliases.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    factory = UtilityFactory()
    for name in LLMFactory().registry():
        llm = factory.get_llm(f"{name}:some:model", api_key="test")
        assert isinstance(llm, ILLMUtility)
        assert llm.model == "some:model"
    for name in [LLMProvider.ANTHROPIC, "claude"]:
        assert isinstance(factory.get_llm(name, api_key="test"), ClaudeLLMUtility)
    for name in [LLMProvider.VERCEL, "vercel_gateway"]:
        assert isinstance(factory.get_llm(name, api_key="test"), VercelGatewayLLMUtility)


TITLE_SCHEMA = {
    "type": "object",
    "required": ["title"],
    "properties": {"title": {"$ref": "#/$defs/title"}},
    "$defs": {"title": {"type": "string"}},
}


def completion(text):
    """Return completion.

    Args:
        text (str): Text.

    Returns:
        dict: Completion result.

    Raises:
        None.
    """
    return {"choices": [{"message": {"content": text}}]}


def mocked_llm(cls, payload):
    """Return mocked llm.

    Args:
        payload (Any): Payload.

    Returns:
        Any: Mocked llm result.

    Raises:
        None.
    """
    return cls(
        api_key="test",
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload)),
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "provider,payload",
    [
        (OpenAILLMUtility, []),
        (OpenAILLMUtility, {"choices": [None]}),
        (OpenAILLMUtility, completion(["bad"])),
        (OpenAILLMUtility, {**completion("{}"), "usage": {"prompt_tokens": -1}}),
        (OpenAILLMUtility, completion("not JSON")),
        (OpenAILLMUtility, completion('{"title":1}')),
        (ClaudeLLMUtility, {"content": [{"type": "text"}]}),
        (GeminiLLMUtility, {"candidates": [{"content": {"parts": 1}}]}),
        (HeroGPULLMUtility, {"output": ["bad"]}),
        (HeroGPULLMUtility, {"error": "unavailable"}),
        (HeroGPULLMUtility, {"status": "failed", "title": "wrong"}),
    ],
)
async def test_invalid_provider_reply_uses_next_provider(provider, payload):
    """Verify that invalid provider reply uses next provider.

    Args:
        provider (Any): Test fixture for provider.
        payload (Any): Test fixture for payload.

    Returns:
        None.

    Raises:
        None.
    """
    broken = mocked_llm(provider, payload)
    valid = mocked_llm(OpenAILLMUtility, completion('{"title":"ok"}'))
    fallback = FallbackLLMUtility([broken, valid])
    result = await fallback.generate("question", schema=TITLE_SCHEMA)
    assert result.data == {"title": "ok"}


@pytest.mark.asyncio
async def test_fallback_validates_text_only_clients_before_returning():
    """Verify that fallback validates text only clients before returning.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    first = OpenAILLMUtility(api_key="test")
    first.generate = AsyncMock(return_value=LLMResponse("{}", "custom", "test"))
    second = mocked_llm(OpenAILLMUtility, completion('{"title":"ok"}'))
    result = await FallbackLLMUtility([first, second]).generate("question", schema=TITLE_SCHEMA)
    assert result.data == {"title": "ok"}


@pytest.mark.asyncio
async def test_prefilled_data_cannot_skip_validation():
    """Verify that prefilled data cannot skip validation.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    first = OpenAILLMUtility(api_key="test")
    first.generate = AsyncMock(return_value=LLMResponse("{}", "custom", "test", data={}))
    second = mocked_llm(OpenAILLMUtility, completion('{"title":"ok"}'))
    assert await FallbackLLMUtility([first, second]).generate_json("question", schema=TITLE_SCHEMA) == {
        "title": "ok"
    }


@pytest.mark.asyncio
async def test_herogpu_accepts_bare_results_only_for_task_models():
    """Verify that herogpu accepts bare results only for task models.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    llm = mocked_llm(HeroGPULLMUtility, {"title": "task"})
    llm.model = "zlm-classifier"
    assert await llm.generate_json("question") == {"title": "task"}
    llm.model = "text"
    with pytest.raises(LLMException, match="no output"):
        await llm.generate("question")


@pytest.mark.asyncio
async def test_service_enforces_schema_and_reports_exhausted_fallback():
    """Verify that service enforces schema and reports exhausted fallback.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    llm = mocked_llm(OpenAILLMUtility, completion("{}"))
    request = GenerateTextServiceInputDTO(prompt="question", response_schema=TITLE_SCHEMA)
    with pytest.raises(LLMException, match="schema"):
        await OpenAIClientService(llm_utility=llm).run(request)
    with pytest.raises(LLMException, match="Every LLM provider failed"):
        await FallbackLLMUtility([llm]).generate_json(request.prompt, schema=TITLE_SCHEMA)


@pytest.mark.asyncio
async def test_remote_schema_references_are_never_retrieved():
    """Verify that remote schema references are never retrieved.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    llm = mocked_llm(OpenAILLMUtility, completion("{}"))
    with pytest.raises(ValueError, match="unresolved"):
        await llm.generate_json("question", schema={"$ref": "https://invalid.test/schema"})


ORDER = {"receipt": "ref", "amount": 500, "currency": "inr", "id": "order_1"}
SESSION = {
    "amount_total": 500,
    "currency": "inr",
    "id": "cs_1",
    "url": "https://checkout.test/session",
    "metadata": {"payment_urn": "ref"},
}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "items,expected",
    [
        ([ORDER], True),
        ([{**ORDER, "amount": 50}], False),
        ([{**ORDER, "currency": "USD"}], False),
        ([{**ORDER, "id": ""}], False),
        ([{**ORDER, "receipt": "different"}], False),
        ([ORDER, ORDER], False),
        ([None], False),
        (None, False),
    ],
)
async def test_recovery_requires_unique_matching_order(items, expected):
    """Verify that recovery requires unique matching order.

    Args:
        items (Any): Test fixture for items.
        expected (Any): Test fixture for expected.

    Returns:
        None.

    Raises:
        None.
    """
    gateway = RazorpayGatewayUtility()
    gateway._http_request = AsyncMock(return_value=httpx.Response(200, json={"items": items}))
    result = await gateway.recover_order(reference="ref", amount=500, currency="INR")
    assert result["ok"] is expected


@pytest.mark.asyncio
@pytest.mark.parametrize("body,expected", [(ORDER, True), ({}, False), ({"amount": 500}, False)])
async def test_created_order_validates_payment_details(body, expected):
    """Verify that created order validates payment details.

    Args:
        body (Any): Payload supplied by the caller.
        expected (Any): Test fixture for expected.

    Returns:
        None.

    Raises:
        None.
    """
    gateway = RazorpayGatewayUtility()
    gateway._http_request = AsyncMock(return_value=httpx.Response(200, json=body))
    result = await gateway.create_order(receipt="ref", amount=500, currency="INR")
    assert result["ok"] is expected


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "response,expected",
    [
        (httpx.Response(200, json=SESSION), True),
        (httpx.Response(200, json={**SESSION, "url": None}), False),
        (httpx.Response(200, json={**SESSION, "id": ""}), False),
        (httpx.Response(200, json={**SESSION, "currency": "USD"}), False),
        (httpx.Response(200, json={**SESSION, "metadata": {"payment_urn": "wrong"}}), False),
        (httpx.Response(200, json={**SESSION, "metadata": None}), False),
        (httpx.Response(200, json={**SESSION, "amount_total": 499}), False),
        (httpx.Response(200, json={**SESSION, "error": "declined"}), False),
        (httpx.Response(200, text="bad"), False),
        (httpx.Response(200, json=[]), False),
        (httpx.Response(502, json=SESSION), False),
    ],
)
async def test_checkout_requires_valid_confirmation(response, expected):
    """Verify that checkout requires valid confirmation.

    Args:
        response (Response): Response sent to the caller.
        expected (Any): Test fixture for expected.

    Returns:
        None.

    Raises:
        None.
    """
    gateway = StripeGatewayUtility()
    gateway._http_request = AsyncMock(return_value=response)
    result = await gateway.create_checkout_session(
        amount=500,
        currency="INR",
        purpose="test",
        payment_urn="ref",
        success_url="https://app.test/ok",
        cancel_url="https://app.test/cancel",
        idempotency_key="ref",
    )
    assert result["ok"] is expected
    assert gateway._http_request.await_args.kwargs["headers"]["Idempotency-Key"] == "ref"


@pytest.mark.asyncio
async def test_paid_session_must_match_requested_id_and_optional_totals():
    """Verify that paid session must match requested id and optional totals.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    gateway = StripeGatewayUtility()
    gateway._http_request = AsyncMock(
        return_value=httpx.Response(200, json={**SESSION, "payment_status": "paid"})
    )
    assert (await gateway.retrieve_checkout_session("cs_1", amount=500, currency="INR"))["ok"]
    assert not (await gateway.retrieve_checkout_session("cs_2"))["ok"]
    assert not (await gateway.retrieve_checkout_session("cs_1", amount=50))["ok"]
    assert (await gateway.retrieve_checkout_session("cs_1", payment_urn="ref"))["ok"]
    assert not (await gateway.retrieve_checkout_session("cs_1", payment_urn="wrong"))["ok"]

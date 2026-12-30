"""Provide reusable vercel gateway LLM operations.

Import VercelGatewayLLMUtility from utilities.llm.vercel.

Class:
    VercelGatewayLLMUtility: Provide reusable vercel gateway LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.vercel import VercelGatewayLLMUtility
    >>> VercelGatewayLLMUtility.__name__
    'VercelGatewayLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class VercelGatewayLLMUtility(OpenAILLMUtility):
    """Provide reusable vercel gateway LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.vercel import VercelGatewayLLMUtility
        >>> VercelGatewayLLMUtility.__name__
        'VercelGatewayLLMUtility'
    """

    provider: str = "vercel_gateway"
    api_url: str = "https://ai-gateway.vercel.sh/v1/chat/completions"
    key_names: tuple[str, ...] = ("VERCEL_AI_GATEWAY_API_KEY", "AI_GATEWAY_API_KEY")
    default_model: str = "openai/gpt-4o-mini"
    max_tokens_field: str = "max_tokens"

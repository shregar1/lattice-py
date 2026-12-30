"""Provide reusable open router LLM operations.

Import OpenRouterLLMUtility from utilities.llm.openrouter.

Class:
    OpenRouterLLMUtility: Provide reusable open router LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.openrouter import OpenRouterLLMUtility
    >>> OpenRouterLLMUtility.__name__
    'OpenRouterLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class OpenRouterLLMUtility(OpenAILLMUtility):
    """Provide reusable open router LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.openrouter import OpenRouterLLMUtility
        >>> OpenRouterLLMUtility.__name__
        'OpenRouterLLMUtility'
    """

    provider: str = "openrouter"
    api_url: str = "https://openrouter.ai/api/v1/chat/completions"
    key_names: tuple[str, ...] = ("OPENROUTER_API_KEY",)
    default_model: str = "qwen/qwen3.7-flash"
    max_tokens_field: str = "max_tokens"

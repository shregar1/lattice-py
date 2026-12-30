"""Provide reusable kimi LLM operations.

Import KimiLLMUtility from utilities.llm.kimi.

Class:
    KimiLLMUtility: Provide reusable kimi LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.kimi import KimiLLMUtility
    >>> KimiLLMUtility.__name__
    'KimiLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class KimiLLMUtility(OpenAILLMUtility):
    """Provide reusable kimi LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.kimi import KimiLLMUtility
        >>> KimiLLMUtility.__name__
        'KimiLLMUtility'
    """

    provider: str = "kimi"
    api_url: str = "https://api.moonshot.cn/v1/chat/completions"
    key_names: tuple[str, ...] = ("KIMI_API_KEY",)
    default_model: str = "moonshot-v1-8k"
    max_tokens_field: str = "max_tokens"

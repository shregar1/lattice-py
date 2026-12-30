"""Provide reusable xiaomi LLM operations.

Import XiaomiLLMUtility from utilities.llm.xiaomi.

Class:
    XiaomiLLMUtility: Provide reusable xiaomi LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.xiaomi import XiaomiLLMUtility
    >>> XiaomiLLMUtility.__name__
    'XiaomiLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class XiaomiLLMUtility(OpenAILLMUtility):
    """Provide reusable xiaomi LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.xiaomi import XiaomiLLMUtility
        >>> XiaomiLLMUtility.__name__
        'XiaomiLLMUtility'
    """

    provider: str = "xiaomi"
    api_url: str = "https://api.xiaomi.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("XIAOMI_API_KEY",)
    default_model: str = "mimax-v1"
    max_tokens_field: str = "max_tokens"

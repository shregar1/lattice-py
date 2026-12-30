"""Provide reusable deep seek LLM operations.

Import DeepSeekLLMUtility from utilities.llm.deepseek.

Class:
    DeepSeekLLMUtility: Provide reusable deep seek LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.deepseek import DeepSeekLLMUtility
    >>> DeepSeekLLMUtility.__name__
    'DeepSeekLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class DeepSeekLLMUtility(OpenAILLMUtility):
    """Provide reusable deep seek LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.deepseek import DeepSeekLLMUtility
        >>> DeepSeekLLMUtility.__name__
        'DeepSeekLLMUtility'
    """

    provider: str = "deepseek"
    api_url: str = "https://api.deepseek.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("DEEPSEEK_API_KEY",)
    default_model: str = "deepseek-chat"
    max_tokens_field: str = "max_tokens"

"""Provide reusable mini max LLM operations.

Import MiniMaxLLMUtility from utilities.llm.minimax.

Class:
    MiniMaxLLMUtility: Provide reusable mini max LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.minimax import MiniMaxLLMUtility
    >>> MiniMaxLLMUtility.__name__
    'MiniMaxLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class MiniMaxLLMUtility(OpenAILLMUtility):
    """Provide reusable mini max LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.minimax import MiniMaxLLMUtility
        >>> MiniMaxLLMUtility.__name__
        'MiniMaxLLMUtility'
    """

    provider: str = "minimax"
    api_url: str = "https://api.minimax.chat/v1/text/chatcompletion_v2"
    key_names: tuple[str, ...] = ("MINIMAX_API_KEY",)
    default_model: str = "abab6.5-chat"
    max_tokens_field: str = "max_tokens"

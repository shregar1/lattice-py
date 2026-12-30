"""Provide reusable grok LLM operations.

Import GrokLLMUtility from utilities.llm.grok.

Class:
    GrokLLMUtility: Provide reusable grok LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.grok import GrokLLMUtility
    >>> GrokLLMUtility.__name__
    'GrokLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class GrokLLMUtility(OpenAILLMUtility):
    """Provide reusable grok LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.grok import GrokLLMUtility
        >>> GrokLLMUtility.__name__
        'GrokLLMUtility'
    """

    provider: str = "grok"
    api_url: str = "https://api.x.ai/v1/chat/completions"
    key_names: tuple[str, ...] = ("XAI_API_KEY", "GROK_API_KEY")
    default_model: str = "grok-2-latest"
    max_tokens_field: str = "max_tokens"

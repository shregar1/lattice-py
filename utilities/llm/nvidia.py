"""Provide reusable nvidia LLM operations.

Import NvidiaLLMUtility from utilities.llm.nvidia.

Class:
    NvidiaLLMUtility: Provide reusable nvidia LLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.nvidia import NvidiaLLMUtility
    >>> NvidiaLLMUtility.__name__
    'NvidiaLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class NvidiaLLMUtility(OpenAILLMUtility):
    """Provide reusable nvidia LLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.nvidia import NvidiaLLMUtility
        >>> NvidiaLLMUtility.__name__
        'NvidiaLLMUtility'
    """

    provider: str = "nvidia"
    api_url: str = "https://integrate.api.nvidia.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("NVIDIA_API_KEY", "NEMOTRON_API_KEY")
    default_model: str = "nvidia/nemotron-4-340b-instruct"
    max_tokens_field: str = "max_tokens"

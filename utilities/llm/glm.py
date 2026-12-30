"""Provide reusable GLMLLM operations.

Import GLMLLMUtility from utilities.llm.glm.

Class:
    GLMLLMUtility: Provide reusable GLMLLM operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.llm.glm import GLMLLMUtility
    >>> GLMLLMUtility.__name__
    'GLMLLMUtility'
"""

from utilities.llm.openai import OpenAILLMUtility


class GLMLLMUtility(OpenAILLMUtility):
    """Provide reusable GLMLLM operations.

    Attributes:
        provider (str): Provider.
        api_url (str): Api url.
        key_names (tuple[str, ...]): Key names.
        default_model (str): Default model.
        max_tokens_field (str): Max tokens field.

    Methods:
        None.

    Example:
        >>> from utilities.llm.glm import GLMLLMUtility
        >>> GLMLLMUtility.__name__
        'GLMLLMUtility'
    """

    provider: str = "glm"
    api_url: str = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    key_names: tuple[str, ...] = ("GLM_API_KEY",)
    default_model: str = "glm-4"
    max_tokens_field: str = "max_tokens"

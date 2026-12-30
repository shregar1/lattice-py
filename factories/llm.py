"""Select and construct LLM implementations.

Import LLMFactory from factories.llm. Resolve registered implementations through the corresponding dependency.

Class:
    LLMFactory: Select and construct LLM implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.llm import LLMFactory
    >>> callable(LLMFactory.registry)
    True
"""

from constants.llm import LLMProvider
from factories.abstraction import IFactory
from services.llm.abstraction import ILLMClientService
from services.llm.anthropic import AnthropicClientService
from services.llm.herogpu import HeroGPUClientService
from services.llm.openai import OpenAIClientService
from services.llm.openrouter import OpenRouterClientService
from services.llm.vercel import VercelClientService


# LLMFactory().get_instance(LLMProvider.ANTHROPIC) gives the client for that provider. Only the
# one asked for is built, so the others need no key.
class LLMFactory(IFactory[ILLMClientService]):
    """Select and construct LLM implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[ILLMClientService]]): Map supported keys to LLM implementations.

    Example:
        >>> from factories.llm import LLMFactory
        >>> callable(LLMFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[ILLMClientService]]:
        """Map supported keys to LLM implementations.

        Args:
            None.

        Returns:
            dict[str, type[ILLMClientService]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            LLMProvider.ANTHROPIC: AnthropicClientService,
            LLMProvider.HEROGPU: HeroGPUClientService,
            LLMProvider.OPENAI: OpenAIClientService,
            LLMProvider.OPENROUTER: OpenRouterClientService,
            LLMProvider.VERCEL: VercelClientService,
        }

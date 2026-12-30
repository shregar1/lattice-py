"""Select and construct service implementations.

Import ServiceFactory from factories.service. Resolve registered implementations through the corresponding dependency.

Class:
    ServiceFactory: Select and construct service implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.service import ServiceFactory
    >>> callable(ServiceFactory.registry)
    True
"""

from typing import Any

from abstractions.service import ServiceLayer
from constants.layer.service import Service
from factories.abstraction import IFactory
from services.llm.anthropic import AnthropicClientService
from services.llm.herogpu import HeroGPUClientService
from services.llm.openai import OpenAIClientService
from services.llm.openrouter import OpenRouterClientService
from services.llm.vercel import VercelClientService
from services.metadata import MetadataService
from services.readiness import ReadinessService
from services.staff_access import StaffAccessService
from services.transaction_log import TransactionLogWriter
from services.upload import UploadService


class ServiceFactory(IFactory[ServiceLayer]):
    # Add each service here under its name in constants/layer/service.py.
    """Select and construct service implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to service implementations.

    Example:
        >>> from factories.service import ServiceFactory
        >>> callable(ServiceFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to service implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            Service.STAFF_ACCESS: StaffAccessService,
            Service.TRANSACTION_LOG: TransactionLogWriter,
            Service.READINESS: ReadinessService,
            Service.UPLOAD: UploadService,
            Service.METADATA: MetadataService,
            Service.ANTHROPIC_CLIENT_SERVICE: AnthropicClientService,
            Service.HEROGPU_CLIENT_SERVICE: HeroGPUClientService,
            Service.OPENAI_CLIENT_SERVICE: OpenAIClientService,
            Service.OPENROUTER_CLIENT_SERVICE: OpenRouterClientService,
            Service.VERCEL_CLIENT_SERVICE: VercelClientService,
        }

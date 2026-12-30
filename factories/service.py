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
from services.upload import UploadService


class ServiceFactory(IFactory[ServiceLayer]):
    # Add each service here under its name in constants/layer/service.py.
    def registry(self) -> dict[str, type[Any]]:
        return {
            Service.UPLOAD: UploadService,
            Service.METADATA: MetadataService,
            Service.ANTHROPIC_CLIENT_SERVICE: AnthropicClientService,
            Service.HEROGPU_CLIENT_SERVICE: HeroGPUClientService,
            Service.OPENAI_CLIENT_SERVICE: OpenAIClientService,
            Service.OPENROUTER_CLIENT_SERVICE: OpenRouterClientService,
            Service.VERCEL_CLIENT_SERVICE: VercelClientService,
        }

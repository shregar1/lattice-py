from importlib import import_module
from typing import Any

# Loaded on demand: the orchestrator and service factories import their whole layer.
_EXPORTS = {
    "IFactory": "factories.abstraction",
    "AgentFactory": "factories.agent",
    "ConfigurationFactory": "factories.configuration",
    "ExceptionFactory": "factories.exception",
    "LLMFactory": "factories.llm",
    "MiddlewareFactory": "factories.middleware",
    "ModelFactory": "factories.model",
    "OrchestratorFactory": "factories.orchestrator",
    "RepositoryFactory": "factories.repository",
    "ServiceFactory": "factories.service",
    "UtilityFactory": "factories.utility",
}

__all__ = list(_EXPORTS)


def __getattr__(name: str) -> Any:
    if name not in _EXPORTS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_EXPORTS[name]), name)

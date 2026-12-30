"""Expose the public interface of factories.

Import shared names from factories and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for factories.
    agent.py: Select and construct agent implementations.
    configuration.py: Select and construct configuration implementations.
    dto.py: Load only the requested schema, including during API declaration imports.
    exception.py: Create fresh exceptions for each failure.
    llm.py: Select and construct LLM implementations.
    middleware.py: Select and construct middleware implementations.
    model.py: Select and construct model implementations.
    orchestrator.py: Select and construct orchestrator implementations.
    repository.py: Select and construct repository implementations.
    service.py: Select and construct service implementations.
    utility.py: Select and construct utility implementations.

Example:
    >>> from factories import agent
"""

from importlib import import_module
from typing import Any

# Loaded on demand: the orchestrator and service factories import their whole layer.
_EXPORTS = {
    "IFactory": "factories.abstraction",
    "AgentFactory": "factories.agent",
    "ConfigurationFactory": "factories.configuration",
    "DTOFactory": "factories.dto",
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
    """Resolve a named attribute on demand.

    Args:
        name (str): Name that identifies the requested item.

    Returns:
        Any: Getattr result.

    Raises:
        AttributeError: Module name has no attribute name.
    """
    if name not in _EXPORTS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_EXPORTS[name]), name)

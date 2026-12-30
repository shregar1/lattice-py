"""Expose the public interface of dependencies.

Import shared names from dependencies and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dependencies.
    agent.py: Resolve agent providers for dependency injection.
    configuration.py: Resolve configuration providers for dependency injection.
    dto.py: Resolve DTO providers for dependency injection.
    exception.py: Resolve exception providers for dependency injection.
    middleware.py: Resolve middleware providers for dependency injection.
    model.py: Resolve model providers for dependency injection.
    orchestrator.py: Resolve orchestrator providers for dependency injection.
    repository.py: Resolve repository providers for dependency injection.
    service.py: Resolve service providers for dependency injection.
    utility.py: Resolve utility providers for dependency injection.

Example:
    >>> from dependencies import agent
"""

from importlib import import_module
from typing import Any

# Loaded on demand: the orchestrator and service factories import their whole layer.
_EXPORTS = {
    "IDependency": "dependencies.abstraction",
    "AgentDependency": "dependencies.agent",
    "ConfigurationDependency": "dependencies.configuration",
    "DTODependency": "dependencies.dto",
    "ExceptionDependency": "dependencies.exception",
    "MiddlewareDependency": "dependencies.middleware",
    "ModelDependency": "dependencies.model",
    "OrchestratorDependency": "dependencies.orchestrator",
    "RepositoryDependency": "dependencies.repository",
    "ServiceDependency": "dependencies.service",
    "UtilityDependency": "dependencies.utility",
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

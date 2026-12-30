"""Expose the public interface of deploy.

Import shared names from deploy and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for deploy.
    release.py: Install immutable release bundles and switch a single systemd host atomically.

Example:
    >>> from deploy import IDeployment
    >>> IDeployment is not None
    True
"""

from deploy.abstraction import IDeployment

__all__ = ["IDeployment"]

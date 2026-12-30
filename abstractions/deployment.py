"""Shared context for deploy.

Import DeploymentLayer from abstractions.deployment.

Class:
    DeploymentLayer: Shared context for deploy.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.deployment import DeploymentLayer
    >>> DeploymentLayer.__name__
    'DeploymentLayer'
"""

from abstractions.abstraction import ILayer


class DeploymentLayer(ILayer):
    """Shared context for deploy.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from abstractions.deployment import DeploymentLayer
        >>> DeploymentLayer.__name__
        'DeploymentLayer'
    """

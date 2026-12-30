"""Define the common interface for deploy.

Extend IDeployment when adding implementations to deploy.

Class:
    IDeployment: Define the shared deployment contract.

Method:
    None.

Var:
    None.

Example:
    >>> from deploy.abstraction import IDeployment
    >>> IDeployment.__name__
    'IDeployment'
"""

from abstractions.deployment import DeploymentLayer


class IDeployment(DeploymentLayer):
    """Define the shared deployment contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from deploy.abstraction import IDeployment
        >>> IDeployment.__name__
        'IDeployment'
    """

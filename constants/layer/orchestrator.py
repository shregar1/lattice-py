"""Define the supported values for orchestrator.

Import Orchestrator from constants.layer.orchestrator.

Class:
    Orchestrator: Define the supported values for orchestrator.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.orchestrator import Orchestrator
    >>> hasattr(Orchestrator, "READINESS")
    True
"""

from constants.layer.abstraction import ILayerConstant


class Orchestrator(ILayerConstant):
    """Define the supported values for orchestrator.

    Attributes:
        READINESS (str): Named value for readiness.
        UPLOAD (str): Named value for upload.
        METADATA (str): Named value for metadata.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.orchestrator import Orchestrator
        >>> hasattr(Orchestrator, "READINESS")
        True
    """

    READINESS = "READINESS"

    UPLOAD = "UPLOAD"
    METADATA = "METADATA"

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__

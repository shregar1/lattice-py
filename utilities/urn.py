"""Provide reusable URN operations.

Import URNUtility from utilities.urn.

Class:
    URNUtility: Provide reusable URN operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.urn import URNUtility
    >>> callable(URNUtility.generate_uuid4)
    True
"""

import secrets
import string
from uuid import UUID, uuid4

try:
    import ulid as _ulid_lib

    _HAS_ULID = True
except ImportError:  # pragma: no cover - ulid is an optional runtime dep
    _ulid_lib = None
    _HAS_ULID = False

from utilities.abstraction import IUtility


class URNUtility(IUtility):
    """Provide reusable URN operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        generate_uuid4() (UUID): Generate uuid4.
        generate_uuid() (str): Generate uuid.
        generate_ulid() (str): Generate ulid.
        generate_random_string(length) (str): Generate random string.
        generate_urn(prefix) (str): Generate urn.

    Example:
        >>> from utilities.urn import URNUtility
        >>> callable(URNUtility.generate_uuid4)
        True
    """

    @staticmethod
    def generate_uuid4() -> UUID:
        """Generate uuid4.

        Args:
            None.

        Returns:
            UUID: Uuid4 returned to the caller.

        Raises:
            None.
        """
        return uuid4()

    @staticmethod
    def generate_uuid() -> str:
        """Generate uuid.

        Args:
            None.

        Returns:
            str: Uuid returned to the caller.

        Raises:
            None.
        """
        return str(uuid4())

    @staticmethod
    def generate_ulid() -> str:
        """Generate ulid.

        Args:
            None.

        Returns:
            str: Ulid returned to the caller.

        Raises:
            NotImplementedError: ULID generation requires the optional 'ulid' dependency. Install it via `pip install ulid-py`.
        """
        if not _HAS_ULID:
            raise NotImplementedError(
                "ULID generation requires the optional 'ulid' dependency. "
                "Install it via `pip install ulid-py`."
            )
        return _ulid_lib.new().str

    @staticmethod
    def generate_random_string(length: int) -> str:
        """Generate random string.

        Args:
            length (int): Length.

        Returns:
            str: Random string returned to the caller.

        Raises:
            None.
        """
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(length))

    def generate_urn(self, prefix: str) -> str:
        """Generate urn.

        Args:
            prefix (str): Prefix.

        Returns:
            str: Urn returned to the caller.

        Raises:
            None.
        """
        return f"urn:{prefix}:{self.generate_uuid4().hex}"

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
        return "URNUtility"

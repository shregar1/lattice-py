"""Provide reusable hashing operations.

Import HashingUtility from utilities.security.hashing.

Class:
    HashingUtility: Provide reusable hashing operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.hashing import HashingUtility
    >>> hasattr(HashingUtility, "MAXIMUM_BYTES")
    True
"""

import bcrypt
from typing import ClassVar

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException
from utilities.security.abstraction import ISecurityUtility


class HashingUtility(ISecurityUtility):
    """Provide reusable hashing operations.

    Attributes:
        MAXIMUM_BYTES (ClassVar[int]): Named value for maximum bytes.
        entity (str): Name used to identify the component within its layer.

    Methods:
        hash(password) (str): Return hash for HashingUtility.
        verify(password, password_hash) (bool): Verify hashing utility.

    Example:
        >>> from utilities.security.hashing import HashingUtility
        >>> hasattr(HashingUtility, "MAXIMUM_BYTES")
        True
    """

    _argon2 = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)

    # Argon2 reads all of a password, so unlike bcrypt it needs no limit to be right. The limit
    # keeps huge texts from costing time and memory. 255 characters of any alphabet fit.
    MAXIMUM_BYTES: ClassVar[int] = 1020

    def hash(self, password: str) -> str:
        """Return hash for HashingUtility.

        Args:
            password (str): Secret supplied for credential verification.

        Returns:
            str: Hash result for HashingUtility.

        Raises:
            BadInputException: The password cannot be longer than self.maximum BYTES bytes.
        """
        if len(password.encode()) > self.MAXIMUM_BYTES:
            raise ExceptionDependency.create(
                BadInputException, f"The password cannot be longer than {self.MAXIMUM_BYTES} bytes"
            )
        return self._argon2.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
        """Verify hashing utility.

        Args:
            password (str): Secret supplied for credential verification.
            password_hash (str): Password hash.

        Returns:
            bool: Whether the verify check succeeds.

        Raises:
            None.
        """
        if len(password.encode()) > self.MAXIMUM_BYTES:
            return False
        try:
            # Only for hashes made before Argon2.
            if password_hash.startswith("$2"):
                return bcrypt.checkpw(password.encode(), password_hash.encode())
            return self._argon2.verify(password_hash, password)
        except (InvalidHashError, VerificationError, ValueError):
            return False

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

import bcrypt
from typing import ClassVar

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from exceptions.http import BadInputException
from utilities.security.abstraction import ISecurityUtility


class HashingUtility(ISecurityUtility):
    _argon2 = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)

    # Argon2 reads all of a password, so unlike bcrypt it needs no limit to be right. The limit
    # keeps huge texts from costing time and memory. 255 characters of any alphabet fit.
    MAXIMUM_BYTES: ClassVar[int] = 1020

    def hash(self, password: str) -> str:
        if len(password.encode()) > self.MAXIMUM_BYTES:
            raise BadInputException(f"The password cannot be longer than {self.MAXIMUM_BYTES} bytes")
        return self._argon2.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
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
        return type(self).__name__

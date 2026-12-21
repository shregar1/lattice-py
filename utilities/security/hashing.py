import bcrypt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from utilities.abstraction import IUtility


class HashingUtility(IUtility):
    _argon2 = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)

    def hash(self, password: str) -> str:
        return self._argon2.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            if password_hash.startswith("$2"):
                return bcrypt.checkpw(password.encode(), password_hash.encode())
            return self._argon2.verify(password_hash, password)
        except (InvalidHashError, VerificationError, ValueError):
            return False

    @property
    def entity(self) -> str:
        return type(self).__name__

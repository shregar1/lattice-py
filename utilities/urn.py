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
    @staticmethod
    def generate_uuid4() -> UUID:
        return uuid4()

    @staticmethod
    def generate_uuid() -> str:
        return str(uuid4())

    @staticmethod
    def generate_ulid() -> str:
        if not _HAS_ULID:
            raise NotImplementedError(
                "ULID generation requires the optional 'ulid' dependency. "
                "Install it via `pip install ulid-py`."
            )
        return _ulid_lib.new().str

    @staticmethod
    def generate_random_string(length: int) -> str:
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(length))

    def generate_urn(self, prefix: str) -> str:
        return f"urn:{prefix}:{self.generate_uuid4().hex}"

    @property
    def entity(self) -> str:
        return "URNUtility"

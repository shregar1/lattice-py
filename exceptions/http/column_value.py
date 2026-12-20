from sqlalchemy.exc import DontWrapMixin

from exceptions.http.errors import BadInputException


# A value that its column cannot hold. SQLAlchemy would hide it in an error of its own without the
# mixin.
class ColumnValueException(BadInputException, DontWrapMixin):
    def __init__(self, field: str, reason: str) -> None:
        super().__init__(f"{field}: {reason}")
        self.field = field

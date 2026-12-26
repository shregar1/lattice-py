import re
import unicodedata
from urllib.parse import quote

from utilities.request.abstraction import IRequestUtility


class ContentDispositionUtility(IRequestUtility):
    SAFE_ASCII = re.compile(r"[^A-Za-z0-9._ -]+")

    # RFC 6266 / RFC 5987: an ASCII filename for old clients and filename* with the exact UTF-8 name.
    @classmethod
    def build(
        cls,
        disposition: str,
        filename: str | None,
        fallback: str = "download",
    ) -> str:
        name = "".join(
            character
            for character in str(filename or "")
            if not unicodedata.category(character).startswith("C")
        ).strip()
        if not name:
            return f'{disposition}; filename="{fallback}"'
        letters = "".join(
            character
            for character in unicodedata.normalize("NFKD", name)
            if not unicodedata.combining(character)
        )
        ascii_name = cls.SAFE_ASCII.sub("_", letters).strip(" ")
        if not ascii_name.strip("._ "):
            ascii_name = fallback
        if ascii_name == name:
            return f'{disposition}; filename="{ascii_name}"'
        return f"{disposition}; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(name, safe='')}"

    @property
    def entity(self) -> str:
        return "ContentDispositionUtility"

from io import BytesIO
from pathlib import PurePath
from zipfile import BadZipFile, ZipFile

from exceptions.http import BadInputException, PayloadTooLargeException

MAX_DOCUMENT_BYTES = 10 * 1024 * 1024
MAX_WORD_ARCHIVE_BYTES = 32 * 1024 * 1024
MAX_WORD_ARCHIVE_ENTRIES = 256

_DOCUMENT_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".doc": "application/msword",
    ".rtf": "application/rtf",
    ".txt": "text/plain",
}


def safe_document_filename(filename: str | None) -> str:
    filename = (filename or "").strip().replace("\\", "/").rsplit("/", 1)[-1].strip()
    if not filename or len(filename) > 255 or any(not char.isprintable() for char in filename):
        raise BadInputException("Use a valid document filename")
    return filename


async def read_document_bytes(file, maximum: int = MAX_DOCUMENT_BYTES) -> bytes:
    # The multipart framework may already have buffered the request. Bound
    # the extra handler read and keep a separate ingress request-body limit.
    size = getattr(file, "size", None)
    if isinstance(size, int) and size > maximum:
        raise PayloadTooLargeException("File exceeds the upload limit")
    data = await file.read(maximum + 1)
    if len(data) > maximum:
        raise PayloadTooLargeException("File exceeds the upload limit")
    if not data:
        raise BadInputException("File is empty")
    return data


def verify_document_type(data: bytes, filename: str, *, allow_legacy_word: bool = False) -> str:
    suffix = PurePath(filename).suffix.lower()
    if suffix == ".pdf" and data.startswith(b"%PDF-"):
        return _DOCUMENT_TYPES[suffix]
    if suffix == ".doc" and allow_legacy_word and data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        return _DOCUMENT_TYPES[suffix]
    if suffix == ".rtf" and data.startswith(b"{\\rtf"):
        return _DOCUMENT_TYPES[suffix]
    if suffix == ".txt":
        try:
            data.decode("utf-8")
            if b"\x00" not in data:
                return _DOCUMENT_TYPES[suffix]
        except UnicodeDecodeError:
            pass
    if suffix == ".docx" and data.startswith(b"PK\x03\x04"):
        try:
            with ZipFile(BytesIO(data)) as archive:
                entries = archive.infolist()
                names = {item.filename.lower() for item in entries}
                if (
                    len(entries) <= MAX_WORD_ARCHIVE_ENTRIES
                    and sum(item.file_size for item in entries) <= MAX_WORD_ARCHIVE_BYTES
                    and {"[content_types].xml", "word/document.xml"} <= names
                    and not any(name.endswith("vbaproject.bin") for name in names)
                    and all(not (item.flag_bits & 1) for item in entries)
                ):
                    return _DOCUMENT_TYPES[suffix]
        except (BadZipFile, RuntimeError, ValueError):
            pass
    raise BadInputException("Unsupported document or file content does not match its extension")

"""Provide uploads document utilities operations.

Import safe_document_filename, read_document_bytes, verify_document_type from utilities.document.uploads.

Class:
    None.

Method:
    safe_document_filename(filename) (str): Return safe document filename.
    read_document_bytes(file, maximum=...) (bytes): Read document bytes.
    verify_document_type(data, filename, *, allow_legacy_word=False) (str): Verify document type.

Var:
    MAX_WORD_ARCHIVE_BYTES (Any): Named value for max word archive bytes.
    MAX_WORD_ARCHIVE_ENTRIES (int): Named value for max word archive entries.

Example:
    >>> from utilities.document.uploads import safe_document_filename
    >>> from inspect import signature
    >>> 'filename' in signature(safe_document_filename).parameters
    True
"""

import re
import zlib
from io import BytesIO
from pathlib import PurePath
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile

from constants.api.size import DOCUMENT_MAX_BYTES as MAX_DOCUMENT_BYTES
from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException, PayloadTooLargeException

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
    """Return safe document filename.

    Args:
        filename (str | None): Name of the file being processed.

    Returns:
        str: Filename returned to the caller.

    Raises:
        BadInputException: Use a valid document filename.
    """
    filename = (filename or "").strip().replace("\\", "/").rsplit("/", 1)[-1].strip()
    if not filename or len(filename) > 255 or any(not char.isprintable() for char in filename):
        raise ExceptionDependency.create(BadInputException, "Use a valid document filename")
    return filename


async def read_document_bytes(file, maximum: int = MAX_DOCUMENT_BYTES) -> bytes:
    # The multipart framework may already have buffered the request. Bound
    # the extra handler read and keep a separate ingress request-body limit.
    """Read document bytes.

    Args:
        file (Any): File supplied for processing.
        maximum (int): Maximum.

    Returns:
        bytes: Data returned to the caller.

    Raises:
        PayloadTooLargeException: File exceeds the upload limit.
        BadInputException: File is empty.
    """
    size = getattr(file, "size", None)
    if isinstance(size, int) and size > maximum:
        raise ExceptionDependency.create(PayloadTooLargeException, "File exceeds the upload limit")
    data = await file.read(maximum + 1)
    if len(data) > maximum:
        raise ExceptionDependency.create(PayloadTooLargeException, "File exceeds the upload limit")
    if not data:
        raise ExceptionDependency.create(BadInputException, "File is empty")
    return data


def _has_plain_xml(archive: ZipFile) -> bool:
    # Word never writes a document type. One could pull in other files or grow without end.
    """Return has plain xml.

    Args:
        archive (ZipFile): Archive.

    Returns:
        bool: Whether the has plain xml check succeeds.

    Raises:
        None.
    """
    for item in archive.infolist():
        if item.filename.lower().endswith((".xml", ".rels")):
            # A plain read expands the whole stream, even past the declared size.
            with archive.open(item) as part:
                text = part.read(item.file_size).replace(b"\x00", b"").upper()
            if b"<!DOCTYPE" in text or b"<!ENTITY" in text:
                return False
    return True


def verify_document_type(data: bytes, filename: str, *, allow_legacy_word: bool = False) -> str:
    """Verify document type.

    Args:
        data (bytes): Input data for this operation.
        filename (str): Name of the file being processed.
        allow_legacy_word (bool): Whether allow legacy word applies.

    Returns:
        str: Verify document type result.

    Raises:
        BadInputException: Unsupported document or file content does not match its extension.
    """
    suffix = PurePath(filename).suffix.lower()
    # Lightweight framing checks catch truncated uploads. They do not parse the whole document.
    if (
        suffix == ".pdf"
        and re.match(rb"%PDF-[12]\.\d[\r\n]", data)
        and b"startxref" in data[-1024:]
        and data[-1024:].rstrip().endswith(b"%%EOF")
    ):
        return _DOCUMENT_TYPES[suffix]
    if suffix == ".doc" and allow_legacy_word and data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        return _DOCUMENT_TYPES[suffix]
    if suffix == ".rtf" and re.match(rb"{\\rtf\d+[^}]", data) and data[-1024:].rstrip().endswith(b"}"):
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
                    len(entries) == len(names) <= MAX_WORD_ARCHIVE_ENTRIES
                    and sum(item.file_size for item in entries) <= MAX_WORD_ARCHIVE_BYTES
                    and {"[content_types].xml", "word/document.xml"} <= names
                    and all(
                        item.file_size > 0
                        for item in entries
                        if item.filename.lower() in {"[content_types].xml", "word/document.xml"}
                    )
                    and not any(name.endswith("vbaproject.bin") for name in names)
                    and all(not (item.flag_bits & 1) for item in entries)
                    # The Office format allows no other methods. Their decoders raise different errors.
                    and all(item.compress_type in (ZIP_STORED, ZIP_DEFLATED) for item in entries)
                    # Entries sharing one stream would repeat its decompression cost.
                    and len({item.header_offset for item in entries}) == len(entries)
                    and archive.testzip() is None
                    and _has_plain_xml(archive)
                ):
                    return _DOCUMENT_TYPES[suffix]
        except (BadZipFile, EOFError, OverflowError, RuntimeError, ValueError, zlib.error):
            pass
    raise ExceptionDependency.create(
        BadInputException, "Unsupported document or file content does not match its extension"
    )

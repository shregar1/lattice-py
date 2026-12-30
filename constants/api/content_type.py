"""Define the supported values for API content type.

Import APIContentType from constants.api.content_type.

Class:
    APIContentType: Define the supported values for API content type.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.content_type import APIContentType
    >>> hasattr(APIContentType, "APPLICATION_JSON")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIContentType(IAPIConstant):
    """Define the supported values for API content type.

    Attributes:
        APPLICATION_JSON (Final[str]): Named value for application json.
        APPLICATION_XML (Final[str]): Named value for application xml.
        APPLICATION_PDF (Final[str]): Named value for application pdf.
        APPLICATION_ZIP (Final[str]): Named value for application zip.
        APPLICATION_GZIP (Final[str]): Named value for application gzip.
        APPLICATION_OCTET_STREAM (Final[str]): Named value for application octet stream.
        APPLICATION_X_WWW_FORM_URLENCODED (Final[str]): Named value for application x www form urlencoded.
        APPLICATION_JAVASCRIPT (Final[str]): Named value for application javascript.
        APPLICATION_MSWORD (Final[str]): Named value for application msword.
        APPLICATION_DOCX (Final[str]): Named value for application docx.
        APPLICATION_XLSX (Final[str]): Named value for application xlsx.
        APPLICATION_PPTX (Final[str]): Named value for application pptx.
        APPLICATION_MSGPACK (Final[str]): Named value for application msgpack.
        APPLICATION_CBOR (Final[str]): Named value for application cbor.
        APPLICATION_X_NDJSON (Final[str]): Named value for application x ndjson.
        TEXT_PLAIN (Final[str]): Named value for text plain.
        TEXT_PLAIN_UTF8 (Final[str]): Named value for text plain utf8.
        TEXT_HTML (Final[str]): Named value for text html.
        TEXT_CSS (Final[str]): Named value for text css.
        TEXT_CSV (Final[str]): Named value for text csv.
        TEXT_XML (Final[str]): Named value for text xml.
        TEXT_MARKDOWN (Final[str]): Named value for text markdown.
        TEXT_EVENT_STREAM (Final[str]): Named value for text event stream.
        MULTIPART_FORM_DATA (Final[str]): Named value for multipart form data.
        MULTIPART_BYTERANGES (Final[str]): Named value for multipart byteranges.
        IMAGE_PNG (Final[str]): Named value for image png.
        IMAGE_JPEG (Final[str]): Named value for image jpeg.
        IMAGE_GIF (Final[str]): Named value for image gif.
        IMAGE_SVG (Final[str]): Named value for image svg.
        IMAGE_WEBP (Final[str]): Named value for image webp.
        IMAGE_ICO (Final[str]): Named value for image ico.
        AUDIO_MPEG (Final[str]): Named value for audio mpeg.
        AUDIO_WAV (Final[str]): Named value for audio wav.
        VIDEO_MP4 (Final[str]): Named value for video mp4.
        VIDEO_WEBM (Final[str]): Named value for video webm.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.content_type import APIContentType
        >>> hasattr(APIContentType, "APPLICATION_JSON")
        True
    """

    APPLICATION_JSON: Final[str] = "application/json"
    APPLICATION_XML: Final[str] = "application/xml"
    APPLICATION_PDF: Final[str] = "application/pdf"
    APPLICATION_ZIP: Final[str] = "application/zip"
    APPLICATION_GZIP: Final[str] = "application/gzip"
    APPLICATION_OCTET_STREAM: Final[str] = "application/octet-stream"
    APPLICATION_X_WWW_FORM_URLENCODED: Final[str] = "application/x-www-form-urlencoded"
    APPLICATION_JAVASCRIPT: Final[str] = "application/javascript"
    APPLICATION_MSWORD: Final[str] = "application/msword"
    APPLICATION_DOCX: Final[str] = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    APPLICATION_XLSX: Final[str] = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    APPLICATION_PPTX: Final[str] = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    APPLICATION_MSGPACK: Final[str] = "application/msgpack"
    APPLICATION_CBOR: Final[str] = "application/cbor"
    APPLICATION_X_NDJSON: Final[str] = "application/x-ndjson"
    TEXT_PLAIN: Final[str] = "text/plain"
    TEXT_PLAIN_UTF8: Final[str] = "text/plain; charset=utf-8"
    TEXT_HTML: Final[str] = "text/html"
    TEXT_CSS: Final[str] = "text/css"
    TEXT_CSV: Final[str] = "text/csv"
    TEXT_XML: Final[str] = "text/xml"
    TEXT_MARKDOWN: Final[str] = "text/markdown"
    TEXT_EVENT_STREAM: Final[str] = "text/event-stream"
    MULTIPART_FORM_DATA: Final[str] = "multipart/form-data"
    MULTIPART_BYTERANGES: Final[str] = "multipart/byteranges"
    IMAGE_PNG: Final[str] = "image/png"
    IMAGE_JPEG: Final[str] = "image/jpeg"
    IMAGE_GIF: Final[str] = "image/gif"
    IMAGE_SVG: Final[str] = "image/svg+xml"
    IMAGE_WEBP: Final[str] = "image/webp"
    IMAGE_ICO: Final[str] = "image/x-icon"
    AUDIO_MPEG: Final[str] = "audio/mpeg"
    AUDIO_WAV: Final[str] = "audio/wav"
    VIDEO_MP4: Final[str] = "video/mp4"
    VIDEO_WEBM: Final[str] = "video/webm"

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
        return "APIContentType"

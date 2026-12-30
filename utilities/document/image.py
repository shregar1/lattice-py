"""Provide image document utilities operations.

Import validated_image, verify_image_format, to_png from utilities.document.image.

Class:
    None.

Method:
    validated_image(data, filename, content_type) (Iterator[Image.Image]): Return validated image.
    verify_image_format(data, filename, content_type) (str): Verify image format.
    to_png(data, filename, content_type) (bytes): Convert the input to png.

Var:
    MAX_IMAGE_PIXELS (int): Named value for max image pixels.
    FORMATS (dict): Named value for formats.

Example:
    >>> from utilities.document.image import validated_image
    >>> from inspect import signature
    >>> 'data' in signature(validated_image).parameters
    True
"""

from collections.abc import Iterator
from contextlib import contextmanager
from io import BytesIO
from pathlib import PurePath

from PIL import Image, ImageOps

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException

MAX_IMAGE_PIXELS = 20_000_000


FORMATS = {
    "PNG": ({".png"}, "image/png"),
    "JPEG": ({".jpg", ".jpeg"}, "image/jpeg"),
    "WEBP": ({".webp"}, "image/webp"),
}


@contextmanager
def validated_image(data: bytes, filename: str, content_type: str | None) -> Iterator[Image.Image]:
    """Return validated image.

    Args:
        data (bytes): Input data for this operation.
        filename (str): Name of the file being processed.
        content_type (str | None): Media type of the payload.

    Returns:
        Iterator[Image.Image]: Values yielded during validated image.

    Raises:
        BadInputException: Image extension does not match its content. Image MIME type does not match its content. Use an image up to 20 megapixels. Use a still image. Use a valid PNG, JPEG or WebP image.
    """
    try:
        with Image.open(BytesIO(data), formats=tuple(FORMATS)) as image:
            suffixes, expected_type = FORMATS[image.format]
            if PurePath(filename).suffix.lower() not in suffixes:
                raise ExceptionDependency.create(
                    BadInputException, "Image extension does not match its content"
                )
            mime = (content_type or "").partition(";")[0].strip().lower()
            if mime != expected_type:
                raise ExceptionDependency.create(
                    BadInputException, "Image MIME type does not match its content"
                )
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise ExceptionDependency.create(BadInputException, "Use an image up to 20 megapixels")
            if getattr(image, "is_animated", False):
                raise ExceptionDependency.create(BadInputException, "Use a still image")
            image.load()
            yield image
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ExceptionDependency.create(BadInputException, "Use a valid PNG, JPEG or WebP image") from exc


def verify_image_format(data: bytes, filename: str, content_type: str | None) -> str:
    """Verify image format.

    Args:
        data (bytes): Input data for this operation.
        filename (str): Name of the file being processed.
        content_type (str | None): Media type of the payload.

    Returns:
        str: Verify image format result.

    Raises:
        None.
    """
    with validated_image(data, filename, content_type) as image:
        return FORMATS[image.format][1]


def to_png(data: bytes, filename: str, content_type: str | None) -> bytes:
    """Convert the input to png.

    Args:
        data (bytes): Input data for this operation.
        filename (str): Name of the file being processed.
        content_type (str | None): Media type of the payload.

    Returns:
        bytes: To png result.

    Raises:
        None.
    """
    with validated_image(data, filename, content_type) as image:
        alpha = "A" in image.getbands() or "transparency" in image.info
        clean = ImageOps.exif_transpose(image).convert("RGBA" if alpha else "RGB")
        clean.info.clear()
        output = BytesIO()
        clean.save(output, format="PNG")
        return output.getvalue()

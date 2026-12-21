from collections.abc import Iterator
from contextlib import contextmanager
from io import BytesIO
from pathlib import PurePath

from PIL import Image, ImageOps

from exceptions.http import BadInputException

MAX_IMAGE_PIXELS = 20_000_000


FORMATS = {
    "PNG": ({".png"}, "image/png"),
    "JPEG": ({".jpg", ".jpeg"}, "image/jpeg"),
    "WEBP": ({".webp"}, "image/webp"),
}


@contextmanager
def validated_image(data: bytes, filename: str, content_type: str | None) -> Iterator[Image.Image]:
    try:
        with Image.open(BytesIO(data), formats=tuple(FORMATS)) as image:
            suffixes, expected_type = FORMATS[image.format]
            if PurePath(filename).suffix.lower() not in suffixes:
                raise BadInputException("Image extension does not match its content")
            mime = (content_type or "").partition(";")[0].strip().lower()
            if mime != expected_type:
                raise BadInputException("Image MIME type does not match its content")
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise BadInputException("Use an image up to 20 megapixels")
            if getattr(image, "is_animated", False):
                raise BadInputException("Use a still image")
            image.load()
            yield image
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise BadInputException("Use a valid PNG, JPEG or WebP image") from exc


def verify_image_format(data: bytes, filename: str, content_type: str | None) -> str:
    with validated_image(data, filename, content_type) as image:
        return FORMATS[image.format][1]


def to_png(data: bytes, filename: str, content_type: str | None) -> bytes:
    with validated_image(data, filename, content_type) as image:
        alpha = "A" in image.getbands() or "transparency" in image.info
        clean = ImageOps.exif_transpose(image).convert("RGBA" if alpha else "RGB")
        clean.info.clear()
        output = BytesIO()
        clean.save(output, format="PNG")
        return output.getvalue()

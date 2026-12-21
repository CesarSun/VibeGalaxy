"""Profile photo processing (D-080, docs/06-seguranca.md §5).

The uploaded file is never stored: it is decoded, cropped to a square, reduced and written
again as a new WebP. Only pixels survive, so the location and any other metadata the phone
recorded are gone.
"""

from __future__ import annotations

from io import BytesIO
from typing import IO, Any

from django.core.files.base import File
from PIL import Image, ImageOps

PHOTO_MAX_BYTES = 5 * 1024 * 1024
PHOTO_MAX_PIXELS = 64_000_000  # above what phones usually save; refuses decompression bombs
PHOTO_SIDE = 512
_FORMATS = ("JPEG", "PNG", "WEBP")  # decided by the file's content, never by its extension


class PhotoRefused(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def process(upload: File[Any] | IO[bytes]) -> bytes:
    """A clean PHOTO_SIDE square WebP, or PhotoRefused (photo_too_big, photo_invalid)."""
    raw = upload.read(PHOTO_MAX_BYTES + 1)
    if len(raw) > PHOTO_MAX_BYTES:
        raise PhotoRefused("photo_too_big")
    try:
        with Image.open(BytesIO(raw), formats=_FORMATS) as source:
            if source.width * source.height > PHOTO_MAX_PIXELS:
                raise PhotoRefused("photo_too_big")
            source.draft("RGB", (PHOTO_SIDE * 2, PHOTO_SIDE * 2))  # JPEG: decode already reduced
            image = ImageOps.exif_transpose(source).convert("RGBA")
        image = ImageOps.fit(image, (PHOTO_SIDE, PHOTO_SIDE), Image.Resampling.LANCZOS)
        clean = Image.new("RGB", image.size, "white")  # new image: carries no metadata
        clean.paste(image, mask=image.getchannel("A"))
        out = BytesIO()
        clean.save(out, "WEBP", quality=85)
    except PhotoRefused:
        raise
    except Image.DecompressionBombError as error:
        raise PhotoRefused("photo_too_big") from error
    except Exception as error:  # decoders raise many types on broken files
        raise PhotoRefused("photo_invalid") from error
    return out.getvalue()

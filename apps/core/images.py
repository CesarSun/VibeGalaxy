"""Safe processing of uploaded images (D-080, docs/06-seguranca.md §5).

The uploaded file is never stored: it is decoded, resized and written again as a new WebP.
Only pixels survive, so the location and any other metadata recorded in it are gone.
"""

from __future__ import annotations

from io import BytesIO
from typing import IO, Any

from django.core.files.base import File
from PIL import Image, ImageOps

_FORMATS = ("JPEG", "PNG", "WEBP")  # decided by the file's content, never by its extension


class ImageRefused(Exception):
    """Codes: too_big, invalid."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def to_webp(
    upload: File[Any] | IO[bytes], size: tuple[int, int], *, crop: bool, max_bytes: int, max_pixels: int
) -> bytes:
    """A clean WebP: exactly `size` when cropping, otherwise the whole image inside `size`."""
    raw = upload.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ImageRefused("too_big")
    try:
        with Image.open(BytesIO(raw), formats=_FORMATS) as source:
            if source.width * source.height > max_pixels:
                raise ImageRefused("too_big")
            source.draft("RGB", (size[0] * 2, size[1] * 2))  # JPEG: decode already reduced
            image = ImageOps.exif_transpose(source).convert("RGBA")
        if crop:
            image = ImageOps.fit(image, size, Image.Resampling.LANCZOS)
        else:
            image.thumbnail(size, Image.Resampling.LANCZOS)
        clean = Image.new("RGB", image.size, "white")  # new image: carries no metadata
        clean.paste(image, mask=image.getchannel("A"))
        out = BytesIO()
        clean.save(out, "WEBP", quality=85)
    except ImageRefused:
        raise
    except Image.DecompressionBombError as error:
        raise ImageRefused("too_big") from error
    except Exception as error:  # decoders raise many types on broken files
        raise ImageRefused("invalid") from error
    return out.getvalue()


SHARE_SIZE = (1200, 630)  # what WhatsApp and the social networks show (Open Graph)


def share_jpeg(raw: bytes) -> bytes:
    """A stored image (already clean) as the JPEG of a link preview (D-095)."""
    with Image.open(BytesIO(raw), formats=_FORMATS) as source:
        image = ImageOps.fit(source.convert("RGB"), SHARE_SIZE, Image.Resampling.LANCZOS)
    out = BytesIO()
    image.save(out, "JPEG", quality=85, optimize=True)
    return out.getvalue()

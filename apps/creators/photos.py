"""Profile photo limits (D-080). The processing itself is shared: apps/core/images.py."""

from __future__ import annotations

from typing import IO, Any

from django.core.files.base import File

from apps.core import images

PHOTO_MAX_BYTES = 5 * 1024 * 1024
PHOTO_MAX_PIXELS = 64_000_000  # above what phones usually save; refuses decompression bombs
PHOTO_SIDE = 512


class PhotoRefused(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def process(upload: File[Any] | IO[bytes]) -> bytes:
    """A clean PHOTO_SIDE square WebP, or PhotoRefused (photo_too_big, photo_invalid)."""
    try:
        return images.to_webp(
            upload,
            (PHOTO_SIDE, PHOTO_SIDE),
            crop=True,
            max_bytes=PHOTO_MAX_BYTES,
            max_pixels=PHOTO_MAX_PIXELS,
        )
    except images.ImageRefused as error:
        raise PhotoRefused(f"photo_{error.code}") from error

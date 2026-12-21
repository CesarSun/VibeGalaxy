"""Profile photo (D-080): processing, metadata removal, storage and the edit screen."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from PIL import Image

from apps.creators import photos, services
from apps.creators.models import CreatorProfile
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.identity import services as identity

GPS_IFD = 0x8825
ORIENTATION = 0x0112


def picture(size: tuple[int, int] = (900, 600), fmt: str = "JPEG", exif: Image.Exif | None = None) -> bytes:
    out = BytesIO()
    image = Image.new("RGB", size, "red")
    image.paste("blue", (0, 0, size[0], size[1] // 2))  # top half blue
    image.save(out, fmt, **({"exif": exif} if exif else {}))
    return out.getvalue()


def refused(raw: bytes) -> str:
    with pytest.raises(photos.PhotoRefused) as error:
        photos.process(BytesIO(raw))
    return error.value.code


@pytest.fixture
def media(settings: Any, tmp_path: Path) -> Path:
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


def stored(media: Path) -> list[Path]:
    return [p for p in media.rglob("*") if p.is_file()]


# --- Processing --------------------------------------------------------------------------------------


def test_photo_loses_location_and_all_metadata() -> None:
    exif = Image.Exif()
    exif[0x010F] = "PhoneMaker"
    exif.get_ifd(GPS_IFD).update({1: "S", 2: (19.0, 55.0, 0.0), 3: "W", 4: (43.0, 56.0, 0.0)})
    raw = picture(exif=exif)
    with Image.open(BytesIO(raw)) as before:
        assert before.getexif().get_ifd(GPS_IFD)  # the test photo really has a location
    clean = photos.process(BytesIO(raw))
    assert b"PhoneMaker" not in clean
    with Image.open(BytesIO(clean)) as after:
        assert (after.format, after.size) == ("WEBP", (photos.PHOTO_SIDE, photos.PHOTO_SIDE))
        assert len(after.getexif()) == 0
        assert not {"exif", "xmp", "icc_profile"} & set(after.info)


def test_photo_is_turned_upright_before_the_orientation_is_erased() -> None:
    exif = Image.Exif()
    exif[ORIENTATION] = 3  # taken upside down
    with Image.open(BytesIO(photos.process(BytesIO(picture(exif=exif))))) as image:
        top = image.convert("RGB").getpixel((256, 40))
    assert isinstance(top, tuple)
    assert top[0] > 200 > top[2]  # red, which was at the bottom, is now on top


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_accepted_formats(fmt: str) -> None:
    assert photos.process(BytesIO(picture(fmt=fmt)))


def test_refuses_other_formats_broken_files_and_oversize(monkeypatch: pytest.MonkeyPatch) -> None:
    assert refused(b"<svg onload='alert(1)'></svg>") == "photo_invalid"
    assert refused(b"") == "photo_invalid"
    assert refused(picture(fmt="GIF")) == "photo_invalid"
    assert refused(picture()[:900]) == "photo_invalid"
    assert refused(b"x" * (photos.PHOTO_MAX_BYTES + 1)) == "photo_too_big"
    monkeypatch.setattr(photos, "PHOTO_MAX_PIXELS", 1000)
    assert refused(picture()) == "photo_too_big"


# --- Storage and screens -----------------------------------------------------------------------------


def form(**extra: Any) -> dict[str, Any]:
    return {"display_name": "Ana Lima", "handle": "analima", "bio": "", "location": "", **extra}


def upload(raw: bytes) -> SimpleUploadedFile:
    return SimpleUploadedFile("my-house.jpg", raw, content_type="image/jpeg")


@pytest.mark.django_db
def test_edit_screen_saves_replaces_and_removes_the_photo(
    media: Path, django_capture_on_commit_callbacks: Any
) -> None:
    user = account()
    profile = named(user)
    client = client_for(user)

    def send(**extra: Any) -> None:
        with django_capture_on_commit_callbacks(execute=True):
            assert client.post(url("creators:edit"), form(**extra)).status_code == 302
        profile.refresh_from_db()

    send(photo=upload(picture()))
    first = profile.avatar.name
    assert first.startswith("avatars/")
    assert "my-house" not in first
    for page in (url("creators:profile", "analima"), url("creators:directory")):
        assert profile.avatar.url in Client().get(page).content.decode()

    send()  # saving the form without a file keeps the photo
    assert profile.avatar.name == first
    send(photo=upload(picture(fmt="PNG")))
    assert profile.avatar.name != first
    assert len(stored(media)) == 1  # the old file is gone

    send(remove_photo="yes")
    assert not profile.avatar
    assert stored(media) == []


@pytest.mark.django_db
def test_bad_photo_shows_the_error_and_saves_nothing(media: Path) -> None:
    user = account()
    profile = named(user)
    response = client_for(user).post(url("creators:edit"), form(bio="New bio", photo=upload(b"not a photo")))
    assert response.status_code == 200
    assert "not a photo we can read" in response.content.decode()
    profile.refresh_from_db()
    assert (profile.bio, bool(profile.avatar), stored(media)) == ("", False, [])


@pytest.mark.django_db
def test_only_editors_change_the_photo_and_deleting_the_account_erases_it(media: Path) -> None:
    user = account()
    profile = named(user)
    photo = services.clean_photo(BytesIO(picture()))
    with pytest.raises(services.ProfileRefused):
        services.set_photo(profile, photo, actor=account("other@example.test"))
    services.set_photo(profile, photo, actor=user)
    assert services.export_profiles(user)["creator_profiles"][0]["photo"]
    assert len(stored(media)) == 1
    identity.delete_account(user)
    assert not CreatorProfile.objects.get(pk=profile.pk).avatar
    assert stored(media) == []

"""Validation des liens externes et des fichiers envoyés."""

import io
from pathlib import Path
from typing import cast

import pytest
from PIL import Image

from services.links import is_allowed_link, is_youtube_link


@pytest.mark.parametrize(
    "url",
    [
        "https://www.youtube.com/watch?v=abc",
        "https://youtu.be/abc",
        "https://music.youtube.com/watch?v=abc",
        "https://soundcloud.com/artiste/titre",
    ],
)
def test_liens_acceptes(url):
    assert is_allowed_link(url)


@pytest.mark.parametrize(
    "url",
    [
        "http://evil.com/?v=youtube.com",  # ancien contournement
        "https://youtube.com.evil.fr/watch",
        "javascript:alert(1)",
        "ftp://youtube.com/x",
        "https://example.com",
        "",
    ],
)
def test_liens_refuses(url):
    assert not is_allowed_link(url)


def test_soundcloud_nest_pas_youtube():
    assert not is_youtube_link("https://soundcloud.com/a/b")


def _png_bytes() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (400, 300), (200, 30, 30)).save(buffer, format="PNG")
    return buffer.getvalue()


def test_lien_externe_refuse_par_l_api(client, admin_headers):
    response = client.patch("/sons/1", data={"lien_ext": "http://evil.com/?youtube.com"}, headers=admin_headers)
    assert response.status_code == 400


def test_svg_refuse(client, admin_headers):
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    response = client.patch("/sons/1", files={"cover_file": ("cover.svg", svg, "image/svg+xml")}, headers=admin_headers)
    assert response.status_code == 415


def test_faux_png_refuse(client, admin_headers):
    response = client.patch("/sons/1", files={"cover_file": ("cover.png", b"pas une image", "image/png")}, headers=admin_headers)
    assert response.status_code == 415


def test_audio_mauvais_format_refuse(client, admin_headers):
    response = client.patch("/sons/1", files={"audio_file": ("page.html", b"<html>", "text/html")}, headers=admin_headers)
    assert response.status_code == 415


def test_audio_trop_lourd_refuse(client, admin_headers, monkeypatch):
    from services import uploads

    monkeypatch.setattr(uploads, "MAX_AUDIO_BYTES", 10)
    response = client.patch("/sons/1", files={"audio_file": ("son.mp3", b"x" * 100, "audio/mpeg")}, headers=admin_headers)
    assert response.status_code == 413


def test_cover_valide_nom_unique(client, admin_headers):
    first = client.patch("/sons/1", files={"cover_file": ("cover.png", _png_bytes(), "image/png")}, headers=admin_headers)
    second = client.patch("/sons/1", files={"cover_file": ("cover.png", _png_bytes(), "image/png")}, headers=admin_headers)
    assert first.status_code == 200 and second.status_code == 200
    cover1, cover2 = first.json()["cover"], second.json()["cover"]
    assert cover1.startswith("media/uploads/covers/") and cover1.endswith(".webp")
    assert cover1 != cover2  # même nom de fichier envoyé, mais pas d'écrasement


def _image_bytes(size, color=(200, 30, 30)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


def _saved_cover(response) -> Image.Image:
    from services import uploads

    assert response.status_code == 200, response.text
    return Image.open(uploads.COVER_DIR / Path(response.json()["cover"]).name)


def test_cover_recadree_en_carre_sans_bandes(client, admin_headers):
    # Image panoramique rouge : avant, elle recevait des bandes blanches en haut et en bas
    png = _image_bytes((1200, 400))
    cover = _saved_cover(client.patch("/sons/2", files={"cover_file": ("large.png", png, "image/png")}, headers=admin_headers))
    assert cover.size == (600, 600)
    for pixel in [(300, 2), (300, 597), (2, 300)]:
        r, g, b = cast(tuple[int, int, int], cover.getpixel(pixel))[:3]
        assert r > 150 and g < 80 and b < 80, pixel


def test_photo_de_telephone_remise_droite(client, admin_headers):
    # Orientation EXIF 6 = photo prise de côté : 400x200 stockée, 200x400 à l'affichage.
    # Moitié haute bleue une fois redressée -> le haut de la cover doit être bleu.
    buffer = io.BytesIO()
    image = Image.new("RGB", (400, 200), (255, 0, 0))
    image.paste((0, 0, 255), (0, 0, 200, 200))  # moitié gauche bleue = haut après rotation
    exif = Image.Exif()
    exif[0x0112] = 6
    image.save(buffer, format="JPEG", exif=exif)
    cover = _saved_cover(
        client.patch("/sons/2", files={"cover_file": ("photo.jpg", buffer.getvalue(), "image/jpeg")}, headers=admin_headers)
    )
    r, _g, b = cast(tuple[int, int, int], cover.getpixel((300, 20)))
    assert b > 150 and r < 100


def test_image_geante_refusee(client, admin_headers, monkeypatch):
    from services import image_processor

    monkeypatch.setattr(image_processor, "MAX_PIXELS", 1000)
    png = _image_bytes((100, 100))
    response = client.patch("/sons/2", files={"cover_file": ("geante.png", png, "image/png")}, headers=admin_headers)
    assert response.status_code == 415


def test_admin_remplace_puis_retire_la_cover(client, admin_headers):
    from services import uploads

    first = client.patch("/sons/3", files={"cover_file": ("a.png", _png_bytes(), "image/png")}, headers=admin_headers)
    first_file = uploads.COVER_DIR / Path(first.json()["cover"]).name
    assert first_file.exists()

    second = client.patch("/sons/3", files={"cover_file": ("b.png", _png_bytes(), "image/png")}, headers=admin_headers)
    assert not first_file.exists()  # l'ancienne cover ne reste pas sur le disque
    second_file = uploads.COVER_DIR / Path(second.json()["cover"]).name

    removed = client.patch("/sons/3", data={"remove_cover": "true"}, headers=admin_headers)
    assert removed.status_code == 200 and removed.json()["cover"] is None
    assert not second_file.exists()
    # Le public voit alors le logo de l'organisation
    assert client.get("/sons/3").json()["cover"].startswith("/logos/")


def test_suppression_limitee_aux_covers_envoyees():
    from services import uploads

    uploads.COVER_DIR.mkdir(parents=True, exist_ok=True)
    voisin = uploads.COVER_DIR.parent / "audio-a-garder.mp3"
    voisin.write_bytes(b"x")
    for path in ["/logos/bde.png", "media/uploads/covers/../audio-a-garder.mp3", "media/uploads/covers/", None]:
        uploads.delete_cover(path)
    assert voisin.exists()

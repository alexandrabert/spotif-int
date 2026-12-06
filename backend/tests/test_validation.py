"""Validation des liens externes et des fichiers envoyés."""

import io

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
    import services.uploads as uploads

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

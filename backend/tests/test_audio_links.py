"""Règles appliquées aux liens convertis en MP3 (sans accès réseau)."""

import pytest

from services.audio_dowloader import (
    MAX_DURATION_SECONDS,
    LinkError,
    _check_info,
    check_link,
)


@pytest.mark.parametrize(
    "info, message",
    [
        ({"_type": "playlist", "entries": [{}, {}]}, "playlist"),
        ({"is_live": True}, "directs"),
        ({"duration": MAX_DURATION_SECONDS + 1}, "trop long"),
    ],
)
def test_morceaux_refuses(info, message):
    with pytest.raises(LinkError, match=message):
        _check_info(info)


def test_morceau_normal_accepte():
    _check_info({"duration": 180})


def test_autre_site_refuse_sans_appel_reseau():
    with pytest.raises(LinkError, match="YouTube et SoundCloud"):
        check_link("https://example.com/son.mp3")

"""Validation des liens externes (YouTube / SoundCloud uniquement)."""

from typing import Optional
from urllib.parse import urlparse

YOUTUBE_DOMAINS = {"youtube.com", "youtu.be", "youtube-nocookie.com"}
SOUNDCLOUD_DOMAINS = {"soundcloud.com"}
ALLOWED_DOMAINS = YOUTUBE_DOMAINS | SOUNDCLOUD_DOMAINS

MAX_URL_LENGTH = 500


def _hostname(url: str) -> Optional[str]:
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return None
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return None
    return parsed.hostname.lower()


def _matches(hostname: str, domains: set[str]) -> bool:
    """'www.youtube.com' et 'music.youtube.com' correspondent à 'youtube.com', mais pas 'youtube.com.evil.fr'."""
    return any(hostname == domain or hostname.endswith("." + domain) for domain in domains)


def is_allowed_link(url: str) -> bool:
    if not url or len(url) > MAX_URL_LENGTH:
        return False
    hostname = _hostname(url)
    return hostname is not None and _matches(hostname, ALLOWED_DOMAINS)


def _link_matches(url: Optional[str], domains: set[str]) -> bool:
    if not url:
        return False
    hostname = _hostname(url)
    return hostname is not None and _matches(hostname, domains)


def is_youtube_link(url: Optional[str]) -> bool:
    return _link_matches(url, YOUTUBE_DOMAINS)


def is_soundcloud_link(url: Optional[str]) -> bool:
    return _link_matches(url, SOUNDCLOUD_DOMAINS)


def is_downloadable_link(url: Optional[str]) -> bool:
    """Liens dont le serveur sait tirer un MP3 (yt-dlp)."""
    return is_youtube_link(url) or is_soundcloud_link(url)

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_FIXTURES_PATH = Path(__file__).with_name("fixtures.json")

with _FIXTURES_PATH.open("r", encoding="utf-8") as handle:
    _FIXTURES: dict[str, Any] = json.load(handle)

_USERS_BY_ID = {
    int(user["id"]): user["username_minet"]
    for user in _FIXTURES.get("users", [])
}

CATEGORIES_DATA: dict[str, dict[str, str | None]] = {
    str(org["id"]): {
        "displayName": org["nom"],
        "color": org.get("color"),
    }
    for org in _FIXTURES.get("organisations", [])
}

MUSIQUES_PAR_CATEGORIE: dict[str, list[dict[str, str]]] = {}
for musique in _FIXTURES.get("musiques", []):
    org_key = str(musique["organisation_id"])
    MUSIQUES_PAR_CATEGORIE.setdefault(org_key, []).append(
        {
            "titre": musique["titre"],
            "auteur": _USERS_BY_ID.get(int(musique["uploader_id"]), "admin"),
            "lien": musique.get("audio_url") or musique.get("lien_ext") or "",
        }
    )

LOCAL_AUDIO_BY_TITLE = {
    musique["titre"]: musique.get("audio_url") or ""
    for musique in _FIXTURES.get("musiques", [])
}

"""
Configuration commune des tests.

- Base SQLite temporaire (la vraie base n'est jamais touchée).
- Faux serveur Keycloak : une clé RSA générée pour les tests signe les tokens,
  et sa clé publique est injectée dans le cache JWKS du backend.
"""

import os
import tempfile
import time
from pathlib import Path

# ⚠️ Doit être fait AVANT d'importer le backend (lu à l'import)
_TMP = Path(tempfile.mkdtemp(prefix="spotifint-tests-"))
os.environ.update(
    DATABASE_PATH=str(_TMP / "test.db"),
    KEYCLOAK_URL="https://keycloak.test",
    KEYCLOAK_REALM="minet",
    KEYCLOAK_CLIENT_ID="spotifint",
    KEYCLOAK_ADMIN_ROLE="spotifint-admin",
    KEYCLOAK_CLIENT_SECRET="secret-de-test",
    KEYCLOAK_CALLBACK_URI="https://spotifint.test/api/auth/callback",
    DEV_ADMIN_TOKEN="jeton-admin-de-test",
    LOG_LEVEL="WARNING",
)

import pytest  # noqa: E402
from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from jose import jwk, jwt  # noqa: E402

import core.auth as auth  # noqa: E402
import core.db as db  # noqa: E402
import services.uploads as uploads  # noqa: E402
from main import app  # noqa: E402

ISSUER = "https://keycloak.test/realms/minet"

_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_PRIVATE_PEM = _private_key.private_bytes(
    serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
).decode()
_public_jwk = jwk.construct(
    _private_key.public_key()
    .public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    .decode(),
    "RS256",
).to_dict()
_public_jwk = {k: (v.decode() if isinstance(v, bytes) else v) for k, v in _public_jwk.items()}
_public_jwk.update(kid="test-key", alg="RS256")


@pytest.fixture(scope="session", autouse=True)
def _database():
    db.init_db()  # crée les tables et charge fixtures.json
    yield


@pytest.fixture(autouse=True)
def _fake_keycloak():
    auth._jwks_cache.update(keys={"keys": [_public_jwk]}, fetched_at=time.time())
    auth._groups_cache.clear()
    yield


@pytest.fixture(autouse=True)
def _uploads_in_tmp(tmp_path, monkeypatch):
    """Les fichiers envoyés pendant les tests vont dans un dossier temporaire."""
    monkeypatch.setattr(uploads, "AUDIO_DIR", tmp_path / "audio")
    monkeypatch.setattr(uploads, "COVER_DIR", tmp_path / "covers")
    yield


@pytest.fixture(autouse=True)
def _no_background_audio_jobs(monkeypatch):
    """Pas de téléchargement ni de normalisation en arrière-plan pendant les tests (testés directement)."""
    import services.download_queue as download_queue

    submitted: list = []
    monkeypatch.setattr(download_queue._executor, "submit", lambda fn, *args: submitted.append(args))
    monkeypatch.setattr(download_queue, "_pending", set())
    yield submitted


def make_token(sub="uuid-etudiant", username="etudiant", roles=(), groups=(), **overrides) -> str:
    claims = {
        "iss": ISSUER,
        "sub": sub,
        "azp": "spotifint",
        "preferred_username": username,
        "given_name": "Prénom",
        "family_name": "Nom",
        "exp": int(time.time()) + 300,
        "realm_access": {"roles": list(roles)},
    }
    if groups is not None:  # groups=None : token sans claim « groups »
        claims["groups"] = list(groups)
    claims.update(overrides)
    return jwt.encode(claims, _PRIVATE_PEM, algorithm="RS256", headers={"kid": "test-key"})


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def client():
    # Sans "with" : pas de lifespan, donc pas de téléchargements YouTube pendant les tests
    return TestClient(app)


@pytest.fixture
def local_client():
    """Client qui se présente comme la machine locale (127.0.0.1)."""
    return TestClient(app, client=("127.0.0.1", 50000))


@pytest.fixture
def user_headers():
    return bearer(make_token())


@pytest.fixture
def admin_headers():
    return bearer(make_token(sub="uuid-modo", username="modo", roles=["spotifint-admin"]))

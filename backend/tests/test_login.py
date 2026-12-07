"""Flux de connexion MiNET côté backend (/auth/login → Keycloak → /auth/callback → /auth/refresh)."""

import base64
import json
from urllib.parse import parse_qs, urlparse

import pytest

import api.auth as login_api
from conftest import make_token
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Comme derrière nginx : HTTPS et API servie sous /api (les cookies ont Path=/api/auth)."""
    return TestClient(app, base_url="https://spotifint.test", root_path="/api")


class FakeTokenResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = json.dumps(self._payload)

    def json(self):
        return self._payload


@pytest.fixture
def fake_keycloak_tokens(monkeypatch):
    """Remplace l'appel au endpoint token de Keycloak et garde les requêtes envoyées."""
    sent = []
    state = {"response": None}

    def fake_post(url, data=None, **kwargs):
        sent.append((url, data))
        if state["response"] is not None:
            return state["response"]
        return FakeTokenResponse(
            payload={
                "access_token": make_token(),
                "expires_in": 300,
                "refresh_token": f"refresh-{len(sent)}",
                "refresh_expires_in": 1800,
            }
        )

    monkeypatch.setattr(login_api.httpx, "post", fake_post)
    return sent, state


def _start_login(client, redirect="/profil"):
    response = client.get("/api/auth/login", params={"redirect": redirect}, follow_redirects=False)
    assert response.status_code == 303
    location = urlparse(response.headers["location"])
    return parse_qs(location.query), location


def test_login_redirige_vers_keycloak(client):
    params, location = _start_login(client)
    assert location.geturl().startswith("https://keycloak.test/realms/minet/protocol/openid-connect/auth")
    assert params["client_id"] == ["spotifint"]
    assert params["redirect_uri"] == ["https://spotifint.test/api/auth/callback"]
    assert params["scope"] == ["openid profile email"]
    assert params["code_challenge_method"] == ["S256"]
    assert "secret-de-test" not in location.geturl()  # le secret ne quitte jamais le backend


def test_callback_complet(client, fake_keycloak_tokens):
    sent, _ = fake_keycloak_tokens
    params, _ = _start_login(client, redirect="/profil")

    response = client.get(
        "/api/auth/callback", params={"code": "code-recu", "state": params["state"][0]}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "https://spotifint.test/profil"

    url, data = sent[0]
    assert url.endswith("/protocol/openid-connect/token")
    assert data["grant_type"] == "authorization_code"
    assert data["client_secret"] == "secret-de-test"
    assert data["code_verifier"]

    cookie = response.headers["set-cookie"]
    assert "spotifint_refresh=refresh-1" in cookie
    assert "HttpOnly" in cookie and "Secure" in cookie and "Path=/api/auth" in cookie

    # Le frontend récupère ensuite un access token
    refreshed = client.post("/api/auth/refresh")
    assert refreshed.status_code == 200
    token = refreshed.json()["access_token"]
    assert client.get("/api/users/current", headers={"Authorization": f"Bearer {token}"}).status_code == 200


def test_callback_state_falsifie_refuse(client, fake_keycloak_tokens):
    sent, _ = fake_keycloak_tokens
    _start_login(client)
    response = client.get("/api/auth/callback", params={"code": "x", "state": "pirate"}, follow_redirects=False)
    assert response.headers["location"].endswith("/login?erreur=expiree")
    assert sent == []  # aucun échange de code


def test_callback_sans_login_prealable_refuse(client, fake_keycloak_tokens):
    response = client.get("/api/auth/callback", params={"code": "x", "state": "y"}, follow_redirects=False)
    assert response.headers["location"].endswith("/login?erreur=expiree")


def test_redirection_externe_ignoree(client, fake_keycloak_tokens):
    params, _ = _start_login(client, redirect="//site-pirate.fr")
    response = client.get(
        "/api/auth/callback", params={"code": "c", "state": params["state"][0]}, follow_redirects=False
    )
    assert response.headers["location"] == "https://spotifint.test/accueil"


def test_refresh_sans_cookie_401(client):
    assert client.post("/api/auth/refresh").status_code == 401


def test_refresh_session_expiree_supprime_le_cookie(client, fake_keycloak_tokens):
    _, state = fake_keycloak_tokens
    client.cookies.set("spotifint_refresh", "vieux", domain="spotifint.test", path="/api/auth")
    state["response"] = FakeTokenResponse(400, {"error": "invalid_grant"})
    response = client.post("/api/auth/refresh")
    assert response.status_code == 401
    assert 'spotifint_refresh=""' in response.headers["set-cookie"] or "Max-Age=0" in response.headers["set-cookie"]


def test_logout_ferme_la_session_keycloak(client, fake_keycloak_tokens):
    sent, _ = fake_keycloak_tokens
    client.cookies.set("spotifint_refresh", "mon-refresh", domain="spotifint.test", path="/api/auth")
    assert client.post("/api/auth/logout").status_code == 204
    url, data = sent[0]
    assert url.endswith("/protocol/openid-connect/logout")
    assert data["refresh_token"] == "mon-refresh"


def test_login_non_configure(client, monkeypatch):
    monkeypatch.setattr(login_api, "KEYCLOAK_CLIENT_SECRET", "")
    response = client.get("/api/auth/login", follow_redirects=False)
    assert response.headers["location"].endswith("/login?erreur=config")


def test_cookie_login_illisible(client):
    client.cookies.set("spotifint_login", base64.urlsafe_b64encode(b"pas du json").decode(), domain="spotifint.test", path="/api/auth")
    response = client.get("/api/auth/callback", params={"code": "x", "state": "y"}, follow_redirects=False)
    assert response.headers["location"].endswith("/login?erreur=expiree")

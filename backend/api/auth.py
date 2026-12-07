"""
Connexion via le Keycloak de MiNET (flux « Authorization Code », côté backend).

Le client Keycloak « spotifint » est confidentiel (il a un CLIENT_SECRET) : c'est
donc le backend, et jamais le navigateur, qui échange le code contre les tokens.

  1. GET  /auth/login     → redirige vers la page de connexion MiNET
  2. GET  /auth/callback  → Keycloak revient ici avec un code ; le backend l'échange
                            contre les tokens (avec le secret) et range le refresh token
                            dans un cookie HttpOnly (illisible par le JavaScript)
  3. POST /auth/refresh   → le frontend récupère un access token (gardé en mémoire)
  4. POST /auth/logout    → ferme la session MiNET et supprime le cookie

Ensuite, le frontend envoie l'access token dans `Authorization: Bearer ...`
et core/auth.py le vérifie comme avant.
"""

import base64
import hashlib
import json
import logging
import os
import secrets
from typing import Any, Optional
from urllib.parse import urlencode, urlparse

import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import RedirectResponse

from core.auth import ISSUER, KEYCLOAK_CLIENT_ID, KEYCLOAK_REALM, KEYCLOAK_URL, decode_token

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])

KEYCLOAK_CLIENT_SECRET = os.getenv("KEYCLOAK_CLIENT_SECRET", "").strip()
# URL (vue du navigateur) de la route /auth/callback, enregistrée chez MiNET.
# Prod : https://spotifint.minet.net/api/auth/callback
CALLBACK_URI = os.getenv("KEYCLOAK_CALLBACK_URI", "http://localhost:5173/api/auth/callback").strip()

_callback = urlparse(CALLBACK_URI)
# Le site est servi à la même adresse que l'API (nginx en prod, proxy Vite en dev)
FRONTEND_ORIGIN = f"{_callback.scheme}://{_callback.netloc}"
# Les cookies ne sont envoyés qu'aux routes /…/auth/* (ex: /api/auth)
COOKIE_PATH = _callback.path.rsplit("/", 1)[0] or "/"
COOKIE_SECURE = _callback.scheme == "https"

REFRESH_COOKIE = "spotifint_refresh"
LOGIN_COOKIE = "spotifint_login"  # state + PKCE + page de retour, le temps de la connexion
LOGIN_COOKIE_MAX_AGE = 600

OIDC = f"{ISSUER}/protocol/openid-connect"
TIMEOUT = 10


def _is_configured() -> bool:
    return bool(KEYCLOAK_URL and KEYCLOAK_REALM and KEYCLOAK_CLIENT_ID and KEYCLOAK_CLIENT_SECRET)


def _safe_redirect(path: Optional[str]) -> str:
    """Uniquement un chemin interne (« //site.fr » enverrait vers un autre site)."""
    if path and path.startswith("/") and not path.startswith("//") and "\\" not in path:
        return path
    return "/accueil"


def _login_error(code: str) -> RedirectResponse:
    response = RedirectResponse(f"{FRONTEND_ORIGIN}/login?erreur={code}", status_code=303)
    response.delete_cookie(LOGIN_COOKIE, path=COOKIE_PATH)
    return response


def _set_cookie(response: Response, name: str, value: str, max_age: Optional[int]) -> None:
    response.set_cookie(
        name,
        value,
        max_age=max_age,
        path=COOKIE_PATH,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",  # « lax » : nécessaire pour le retour depuis keycloak.minet.net
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(REFRESH_COOKIE, path=COOKIE_PATH, secure=COOKIE_SECURE, httponly=True, samesite="lax")


def _token_request(data: dict[str, str]) -> dict[str, Any]:
    """Appel au endpoint « token » de Keycloak, authentifié avec le secret du client."""
    data = {**data, "client_id": KEYCLOAK_CLIENT_ID, "client_secret": KEYCLOAK_CLIENT_SECRET}
    try:
        response = httpx.post(f"{OIDC}/token", data=data, timeout=TIMEOUT)
    except httpx.HTTPError as exc:
        logger.error("Keycloak injoignable: %s", exc)
        raise HTTPException(status_code=503, detail="Serveur d'authentification injoignable")
    if response.status_code != 200:
        # 400 invalid_grant = code / refresh token expiré ou déjà utilisé
        logger.info("Keycloak a refusé la demande de token (%s): %s", response.status_code, response.text[:200])
        raise HTTPException(status_code=401, detail="Session expirée, reconnecte-toi")
    return response.json()


def _store_refresh_token(response: Response, tokens: dict[str, Any]) -> None:
    refresh_token = tokens.get("refresh_token")
    if refresh_token:
        # refresh_expires_in = 0 → pas d'expiration fixe : cookie de session
        max_age = int(tokens.get("refresh_expires_in") or 0) or None
        _set_cookie(response, REFRESH_COOKIE, refresh_token, max_age)


def _pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return verifier, challenge


@router.get("/login")
def login(redirect: Optional[str] = None):
    """Redirige vers la page de connexion MiNET (équivalent de keycloak_openid.auth_url)."""
    if not _is_configured():
        logger.error("Connexion MiNET non configurée (KEYCLOAK_* dans backend/.env)")
        return _login_error("config")

    state = secrets.token_urlsafe(32)  # protège contre la falsification du retour (CSRF)
    verifier, challenge = _pkce_pair()
    params = {
        "client_id": KEYCLOAK_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": CALLBACK_URI,
        "scope": "openid profile email",
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    }
    response = RedirectResponse(f"{OIDC}/auth?{urlencode(params)}", status_code=303)
    login_data = {"state": state, "verifier": verifier, "redirect": _safe_redirect(redirect)}
    encoded = base64.urlsafe_b64encode(json.dumps(login_data).encode()).decode()
    _set_cookie(response, LOGIN_COOKIE, encoded, LOGIN_COOKIE_MAX_AGE)
    return response


@router.get("/callback")
def callback(request: Request, code: Optional[str] = None, state: Optional[str] = None, error: Optional[str] = None):
    """Retour de Keycloak : échange du code contre les tokens, puis retour sur le site."""
    if error:
        logger.info("Connexion MiNET annulée ou refusée: %s", error)
        return _login_error("refus")

    try:
        login_data = json.loads(base64.urlsafe_b64decode(request.cookies.get(LOGIN_COOKIE, "")))
    except (ValueError, TypeError):
        login_data = {}
    if not code or not state or not secrets.compare_digest(str(login_data.get("state", "")), state):
        return _login_error("expiree")

    try:
        tokens = _token_request(
            {
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": CALLBACK_URI,
                "code_verifier": str(login_data.get("verifier", "")),
            }
        )
        decode_token(tokens["access_token"])  # vérifie signature, émetteur et client
    except (HTTPException, KeyError):
        return _login_error("echec")

    response = RedirectResponse(f"{FRONTEND_ORIGIN}{_safe_redirect(login_data.get('redirect'))}", status_code=303)
    response.delete_cookie(LOGIN_COOKIE, path=COOKIE_PATH)
    _store_refresh_token(response, tokens)
    return response


@router.post("/refresh")
def refresh(request: Request, response: Response):
    """Donne un access token neuf au frontend, grâce au refresh token du cookie."""
    response.headers["Cache-Control"] = "no-store"
    refresh_token = request.cookies.get(REFRESH_COOKIE)
    if not refresh_token or not _is_configured():
        raise HTTPException(status_code=401, detail="Non connecté")
    try:
        tokens = _token_request({"grant_type": "refresh_token", "refresh_token": refresh_token})
    except HTTPException as exc:
        if exc.status_code == 401:
            # Session MiNET terminée : on supprime le cookie devenu inutile
            failed = Response(status_code=401, content='{"detail":"Session expirée"}', media_type="application/json")
            _clear_refresh_cookie(failed)
            return failed
        raise
    _store_refresh_token(response, tokens)  # Keycloak peut renouveler le refresh token
    return {"access_token": tokens["access_token"], "expires_in": tokens.get("expires_in", 300)}


@router.post("/logout", status_code=204)
def logout(request: Request):
    """Ferme la session MiNET (côté Keycloak) et supprime le cookie."""
    refresh_token = request.cookies.get(REFRESH_COOKIE)
    if refresh_token and _is_configured():
        try:
            httpx.post(
                f"{OIDC}/logout",
                data={
                    "client_id": KEYCLOAK_CLIENT_ID,
                    "client_secret": KEYCLOAK_CLIENT_SECRET,
                    "refresh_token": refresh_token,
                },
                timeout=TIMEOUT,
            )
        except httpx.HTTPError as exc:
            logger.warning("Déconnexion Keycloak impossible: %s", exc)
    response = Response(status_code=204)
    _clear_refresh_cookie(response)
    return response

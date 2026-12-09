"""
Authentification via le Keycloak de MiNET (OpenID Connect).

Le frontend obtient un access token (JWT) via le backend (voir api/auth.py) et
l'envoie dans le header `Authorization: Bearer <token>`. Ici on :
  1. vérifie la signature du JWT avec les clés publiques (JWKS) du realm,
  2. vérifie l'émetteur (issuer), l'expiration et le client (azp),
  3. crée / met à jour l'utilisateur local correspondant.
"""

import logging
import os
import secrets
import threading
import time
from typing import Any, cast

import httpx
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, select

from core.db import get_session
from models.models import User

logger = logging.getLogger(__name__)

KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "").rstrip("/")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "")
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID", "")
# Rôle Keycloak (realm ou client) qui donne les droits de modération
KEYCLOAK_ADMIN_ROLE = os.getenv("KEYCLOAK_ADMIN_ROLE", "spotifint-admin")
# Groupes MiNET qui donnent aussi les droits de modération
# (cluster-dev = équipe dev / LDAP, cluster-prod = équipe prod)
ADMIN_GROUPS = {
    group.strip().strip("/")
    for group in os.getenv("KEYCLOAK_ADMIN_GROUPS", "cluster-dev,cluster-prod").split(",")
    if group.strip()
}

# --- ACCÈS ADMIN TEMPORAIRE (développement uniquement) ---
# Si DEV_ADMIN_TOKEN est défini dans backend/.env, ce jeton donne les droits admin,
# UNIQUEMENT pour des requêtes venant de la machine locale. À retirer dès que
# Keycloak MiNET est configuré.
DEV_ADMIN_TOKEN = os.getenv("DEV_ADMIN_TOKEN", "").strip()
DEV_ADMIN_USERNAME = "dev-admin"
LOCAL_HOSTS = {"127.0.0.1", "::1", "localhost"}

if DEV_ADMIN_TOKEN:
    logger.warning(
        "⚠️  ACCÈS ADMIN TEMPORAIRE ACTIVÉ (DEV_ADMIN_TOKEN) — local uniquement. "
        "À retirer de backend/.env dès que Keycloak MiNET fonctionne."
    )

ISSUER = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}"
JWKS_URL = f"{ISSUER}/protocol/openid-connect/certs"
USERINFO_URL = f"{ISSUER}/protocol/openid-connect/userinfo"
JWKS_CACHE_SECONDS = 3600
GROUPS_CACHE_SECONDS = 300

# Groupes lus via /userinfo quand ils ne sont pas dans le token : {sub: (groupes, date)}
_groups_cache: dict[str, tuple[list[str], float]] = {}

_jwks_cache: dict[str, Any] = {"keys": None, "fetched_at": 0.0}
_jwks_lock = threading.Lock()  # un seul téléchargement des clés à la fois

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str = "Authentification requise") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def _get_jwks(force_refresh: bool = False) -> dict[str, Any]:
    """Récupère (et met en cache) les clés publiques du realm Keycloak."""
    def cache_is_fresh() -> bool:
        return (
            _jwks_cache["keys"] is not None
            and time.time() - _jwks_cache["fetched_at"] < JWKS_CACHE_SECONDS
        )

    if not force_refresh and cache_is_fresh():
        return cast(dict[str, Any], _jwks_cache["keys"])
    # Rafraîchissement forcé limité à 1/min (évite qu'un faux token spamme Keycloak)
    if force_refresh and _jwks_cache["keys"] is not None and time.time() - _jwks_cache["fetched_at"] < 60:
        return cast(dict[str, Any], _jwks_cache["keys"])

    with _jwks_lock:
        # Un autre thread a peut-être déjà rafraîchi le cache pendant qu'on attendait
        if not force_refresh and cache_is_fresh():
            return cast(dict[str, Any], _jwks_cache["keys"])
        return _download_jwks()


def _download_jwks() -> dict[str, Any]:
    if not KEYCLOAK_URL or not KEYCLOAK_REALM:
        logger.error("KEYCLOAK_URL / KEYCLOAK_REALM non configurés (.env)")
        raise HTTPException(status_code=503, detail="Authentification non configurée")

    try:
        response = httpx.get(JWKS_URL, timeout=5)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        logger.error("Impossible de récupérer les clés Keycloak: %s", exc)
        raise HTTPException(status_code=503, detail="Serveur d'authentification injoignable")

    _jwks_cache["keys"] = response.json()
    _jwks_cache["fetched_at"] = time.time()
    return cast(dict[str, Any], _jwks_cache["keys"])


def _find_signing_key(token: str) -> dict[str, Any]:
    try:
        kid = jwt.get_unverified_header(token).get("kid")
    except JWTError:
        raise _unauthorized("Token mal formé")

    for refresh in (False, True):  # on retente une fois si Keycloak a changé ses clés
        for key in _get_jwks(force_refresh=refresh).get("keys", []):
            if key.get("kid") == kid:
                return key
    raise _unauthorized("Clé de signature inconnue")


def decode_token(token: str) -> dict[str, Any]:
    """Vérifie un access token Keycloak et retourne ses claims."""
    key = _find_signing_key(token)
    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=[key.get("alg", "RS256")],
            issuer=ISSUER,
            # Les access tokens Keycloak ont souvent aud="account" :
            # on vérifie plutôt le client émetteur (azp) juste après.
            options={"verify_aud": False},
        )
    except JWTError as exc:
        raise _unauthorized(f"Token invalide: {exc}")

    if KEYCLOAK_CLIENT_ID and claims.get("azp") != KEYCLOAK_CLIENT_ID:
        raise _unauthorized("Token émis pour un autre client")
    return claims


def _token_roles(claims: dict[str, Any]) -> set[str]:
    roles = set(claims.get("realm_access", {}).get("roles", []))
    client_access = claims.get("resource_access", {}).get(KEYCLOAK_CLIENT_ID, {})
    roles.update(client_access.get("roles", []))
    return roles


def _token_groups(claims: dict[str, Any]) -> set[str]:
    """Groupes Keycloak : « /cluster-dev » (chemin complet) ou « cluster-dev »."""
    groups = set()
    for group in claims.get("groups") or []:
        name = str(group).strip("/")
        groups.add(name)
        groups.add(name.rsplit("/", 1)[-1])  # sous-groupe : « minet/cluster-dev » → « cluster-dev »
    return groups


def is_admin(claims: dict[str, Any]) -> bool:
    """
    Admin = membre d'un groupe MiNET autorisé (cluster-dev / cluster-prod) ou rôle spotifint-admin.
    Les droits viennent uniquement de Keycloak : un retrait chez MiNET prend effet tout de suite.
    """
    return KEYCLOAK_ADMIN_ROLE in _token_roles(claims) or bool(ADMIN_GROUPS & _token_groups(claims))


def _add_groups_from_userinfo(claims: dict[str, Any], token: str) -> None:
    """
    Si le client Keycloak ne met pas les groupes dans le token, on les demande
    à /userinfo (comme user_info.get("groups") côté MiNET). Mis en cache 5 min.
    """
    if "groups" in claims:
        return
    sub = claims.get("sub", "")
    cached = _groups_cache.get(sub)
    if cached and time.time() - cached[1] < GROUPS_CACHE_SECONDS:
        claims["groups"] = cached[0]
        return
    groups: list[str] = []
    try:
        response = httpx.get(USERINFO_URL, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        response.raise_for_status()
        groups = list(response.json().get("groups") or [])
    except (httpx.HTTPError, ValueError) as exc:
        logger.warning("Groupes Keycloak illisibles (/userinfo): %s", exc)
    _groups_cache[sub] = (groups, time.time())
    claims["groups"] = groups


def _get_or_create_user(session: Session, claims: dict[str, Any]) -> User:
    """
    Retrouve l'utilisateur local lié au compte MiNET, ou le crée au premier login.
    On n'écrit en base que si nécessaire (premier login / changement d'identifiant),
    pour ne pas solliciter SQLite à chaque requête.
    """
    sub = claims.get("sub")
    username = claims.get("preferred_username")
    if not sub or not username:
        raise _unauthorized("Token incomplet (sub / preferred_username manquant)")

    user = session.exec(select(User).where(User.keycloak_id == sub)).first()
    if user is not None and user.username_minet == username:
        return user  # cas courant : aucune écriture

    if user is None:
        # Premier login : on rattache un compte pré-existant jamais lié (ex: auteur des fixtures)
        user = session.exec(
            select(User).where(User.username_minet == username, col(User.keycloak_id).is_(None))
        ).first()
    if user is None:
        user = User(username_minet=username)

    user.keycloak_id = sub
    user.username_minet = username
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        # Deux requêtes du même utilisateur ont créé le compte en même temps
        session.rollback()
        user = session.exec(select(User).where(User.keycloak_id == sub)).first()
        if user is None:
            raise _unauthorized("Impossible de créer le compte")
        return user
    session.refresh(user)
    return user


def _dev_admin_claims(token: str, request: Request) -> dict[str, Any] | None:
    """Claims factices pour l'accès admin temporaire (local uniquement)."""
    if not DEV_ADMIN_TOKEN or not secrets.compare_digest(token, DEV_ADMIN_TOKEN):
        return None
    client_host = request.client.host if request.client else ""
    if client_host not in LOCAL_HOSTS:
        logger.warning("Jeton admin temporaire refusé depuis %s (local uniquement)", client_host)
        raise _unauthorized("Accès admin temporaire refusé hors de la machine locale")
    return {
        "sub": "dev-admin-local",
        "preferred_username": DEV_ADMIN_USERNAME,
        "given_name": "Admin",
        "family_name": "temporaire",
        "realm_access": {"roles": [KEYCLOAK_ADMIN_ROLE]},
    }


def get_token_claims(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict[str, Any] | None:
    """Claims du token vérifié, ou None si pas de token (FastAPI ne l'évalue qu'une fois par requête)."""
    if credentials is None:
        return None
    dev_claims = _dev_admin_claims(credentials.credentials, request)
    if dev_claims is not None:
        return dev_claims
    claims = decode_token(credentials.credentials)
    _add_groups_from_userinfo(claims, credentials.credentials)
    return claims


def get_optional_user(
    claims: dict[str, Any] | None = Depends(get_token_claims),
    session: Session = Depends(get_session),
) -> User | None:
    """Utilisateur connecté s'il y a un token, sinon None (routes publiques)."""
    if claims is None:
        return None
    return _get_or_create_user(session, claims)


def get_current_user(user: User | None = Depends(get_optional_user)) -> User:
    """Exige un utilisateur connecté."""
    if user is None:
        raise _unauthorized()
    return user


def require_admin(
    user: User = Depends(get_current_user),
    claims: dict[str, Any] | None = Depends(get_token_claims),
) -> User:
    """Exige les droits d'administration (groupe MiNET ou rôle Keycloak)."""
    if not claims or not is_admin(claims):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Droits administrateur requis")
    return user

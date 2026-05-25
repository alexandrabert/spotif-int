import logging
from typing import List, Union
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from core.db import get_session
from models.models import User

logger = logging.getLogger(__name__)

# Utilisation de HTTPBearer pour gérer le header "Authorization: Bearer <TOKEN>"
auth_scheme = HTTPBearer()
router = APIRouter(prefix="/users", tags=["Users"])

# --- LOGIQUE D'AUTHENTIFICATION (TOKEN) ---

async def get_current_user(
    token: HTTPAuthorizationCredentials = Depends(auth_scheme),
    session: Session = Depends(get_session)
) -> User:
    """
    Vérifie le token et récupère l'utilisateur.
    Note : Remplacez la logique 'token.credentials' par un vrai décodage JWT (PyJWT/python-jose).
    """
    # Pour l'instant, on simule : le token est le username_minet directement
    username = token.credentials 
    
    statement = select(User).where(User.username_minet == username)
    user = session.exec(statement).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou utilisateur introuvable",
        )
    return user

# --- ROUTES ---

@router.get("/current", response_model=User)
def read_user_current(current_user: User = Depends(get_current_user)):
    """Récupère l'utilisateur actuellement connecté"""
    return current_user

@router.get("/{id}", response_model=User)
def get_user(
    id: str, 
    session: Session = Depends(get_session)
):
    """
    Récupère un utilisateur par son ID (nombre) ou son username_minet (texte).
    """
    # Si l'identifiant est numérique
    if id.isdigit():
        user = session.get(User, int(id))
    else:
        # Sinon on cherche par username
        statement = select(User).where(User.username_minet == id)
        user = session.exec(statement).first()
        
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    return user
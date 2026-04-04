# Plan d'architecture de la base de données
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, List

class Organisation(SQLModel, table=True):
    """
    Représente une organisation (ex: école, entreprise) à laquelle les utilisateurs peuvent appartenir.
    Une organisation peut être une association, un club d'une asso ou un mandta d'un club ou d'une asso.
        ID
        Nom
        Parent (pour les associations qui sont des sous-structures d'une organisation plus grande)
    """
    # Infos de base
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str = Field(index=True, unique=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="organisation.id")

    # Visibilité
    public: bool = Field(default=False) # Enlever toutes les musiques de cette organisation des listes publiques (même via recherche du titre)

    # Date de création et de suppression
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_suppression: Optional[datetime] = None



class Musique(SQLModel, table=True):
    """
    Représente une pièce musicale dans la base de données.
        ID
        Titre
        Auteur
        Album
        Année
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    titre: str
    auteur: str = Field(default=None, foreign_key="organisation.id")
    
    # Fichiers
    fichier: str # Ex: "uploads/audio/nom_du_son.mp3"
    lien_ext: Optional[str] = None # Ex: "https://soundcloud.com/mon_son"
    cover_img: Optional[str] = None
    
    # Statut pour la modération
    statut: str = Field(default="en_attente") # "validee", "refusee", "masqué"
    uploarder_name : str = Field(default=None) # Nom de l'uploadeur
    
    # Date de création
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_suppression: Optional[datetime] = None

    # Popularite
    liked_musiques : int = Field(default=0)
    vues : int = Field(default=0)


class User(SQLModel, table=True):
    """
    Représente un utilisateur dans la base de données.
        ID
        Minet_UID (ID unique du SSO)
        Display_Name
        Is_Admin
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    unsername_minet : str = Field(index=True, unique=True) # ID unique du SSO
    admin: bool = Field(default=False)
    liked_musiques : List["LikedMusique"] = Relationship(back_populates="user") # Musiques que l'utilisateur a likées
    playlists : List["Playlist"] = Relationship(back_populates="user") # Playlists créées par l'utilisateur
    listen_history : List["ListenHistory"] = Relationship(back_populates="user") # Historique d'écoute de l'utilisateur
    

class Vedette(SQLModel, table=True):
    """
    Représente un (ou deux) titres en vedette (ex: artiste, groupe) dans la base de données.
        ID
        Musique_ID
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    musique_id: int = Field(foreign_key="musique.id")


class PlaylistMusique(SQLModel, table=True):
    """
    Représente une relation entre une playlist et une musique.
        Playlist_ID
        Musique_ID
    """
    playlist_id: int = Field(foreign_key="playlist.id", primary_key=True)
    musique_id: int = Field(foreign_key="musique.id", primary_key=True)


class Playlist(SQLModel, table=True):
    """
    Représente une playlist dans la base de données.
        ID
        Nom
        User_ID
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str
    user_id: int = Field(foreign_key="user.id")
    user : Optional[User] = Relationship(back_populates="playlists")


class LikedMusique(SQLModel, table=True):
    """
    Représente une relation de "like" entre un utilisateur et une musique.
        User_ID
        Musique_ID
    """
    user_id: int = Field(foreign_key="user.id")
    user : Optional[User] = Relationship(back_populates="liked_musiques")
    musique_id: int = Field(foreign_key="musique.id")
    musique : Optional[Musique] = Relationship(back_populates="liked_musiques")


class ListenHistory(SQLModel, table=True):
    """
    Représente l'historique d'écoute d'un utilisateur.
        User_ID
        Musique_ID
        Timestamp
    """
    user_id: int = Field(foreign_key="user.id")
    musique_id: int = Field(foreign_key="musique.id")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user : Optional[User] = Relationship(back_populates="listen_history")
    musique : Optional[Musique] = Relationship(back_populates="listen_history")
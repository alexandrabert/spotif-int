from datetime import UTC, datetime
from enum import Enum
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


def utc_now() -> datetime:
    """Date et heure actuelles en UTC, avec fuseau (exigé par SQLModel)."""
    return datetime.now(UTC)


def parse_utc(value: str) -> datetime:
    """Date ISO des fixtures ; sans fuseau, elle est considérée comme UTC."""
    parsed = datetime.fromisoformat(value)  # accepte aussi le suffixe « Z »
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


# --- ENUMS --- #
class TypeOrganisation(str, Enum):
    association = "association"
    club = "club"
    mandat = "mandat"
    liste = "liste"
    crew = "crew"


class StatutMusique(str, Enum):
    EN_ATTENTE = "en_attente"
    VALIDEE = "validee"
    REFUSEE = "refusee"
    MASQUEE = "masquee"

class StatutOrganisation(str, Enum):
    PUBLIC = "public"
    PRIVE = "masquee"

# --- MODELES DE DONNEES --- #


class Organisation(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nom: str = Field(index=True, unique=True)
    type: TypeOrganisation = Field(default=TypeOrganisation.association)
    lien: str | None = Field(default=None)

    logo: str | None = Field(default=None)
    status: StatutOrganisation = Field(default=StatutOrganisation.PUBLIC)
    # Ancien tag « liste élue » : la liste élue est maintenant de type « mandat » (colonne gardée, inutilisée)
    elue: bool = Field(default=False)

    @property
    def statut(self) -> StatutOrganisation:
        return self.status

    @statut.setter
    def statut(self, value: StatutOrganisation) -> None:
        self.status = value

    # Relations Hiérarchiques
    parent_id: int | None = Field(default=None, foreign_key="organisation.id")
    parent: Optional["Organisation"] = Relationship(
        back_populates="enfants",
        sa_relationship_kwargs={"remote_side": "Organisation.id"},
    )
    enfants: List["Organisation"] = Relationship(back_populates="parent")

    # Relation avec Musique
    musiques: List["Musique"] = Relationship(back_populates="organisation")

    date_creation: datetime = Field(default_factory=utc_now)
    date_suppression: datetime | None = None

    color: str | None = None  


class User(SQLModel, table=True):
    """
    Données minimales (RGPD) : l'identité (nom, prénom, email, rôle admin)
    reste chez MiNET et est lue depuis le token Keycloak à chaque requête.
    """

    id: int | None = Field(default=None, primary_key=True)
    # "sub" du token Keycloak (UUID). None = compte pas encore rattaché.
    keycloak_id: str | None = Field(default=None, unique=True, index=True)
    username_minet: str = Field(index=True, unique=True)

    # Relations
    musiques_proposees: List["Musique"] = Relationship(back_populates="uploadeur")
    playlists: List["Playlist"] = Relationship(back_populates="user")
    liked_musiques: List["LikedMusique"] = Relationship(back_populates="user")
    listen_history: List["ListenHistory"] = Relationship(back_populates="user")


class Musique(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    titre: str

    organisation_id: int = Field(foreign_key="organisation.id")
    organisation: Optional[Organisation] = Relationship(back_populates="musiques")

    audio_url: str | None = None
    # Volume ramené à -14 LUFS (services/audio_normalizer.py) : tous les sons ont le même niveau
    audio_normalise: bool = Field(default=False)
    lien_ext: str | None = None
    cover: str | None = None

    status: StatutMusique = Field(default=StatutMusique.EN_ATTENTE)

    uploader_id: int = Field(foreign_key="user.id")
    uploadeur: Optional[User] = Relationship(back_populates="musiques_proposees")

    liked: int = Field(default=0)
    # Écoutes complètes de comptes MiNET (voir api/ecoutes.py)
    vues: int = Field(default=0)
    # Durée en secondes, mesurée une seule fois sur le serveur (ffprobe) ; vide tant que pas mesurée
    duree: float | None = None

    date_creation: datetime = Field(default_factory=utc_now)
    # Première mise en ligne par la modération (masquer puis republier ne la change pas).
    # Vide pour les sons publiés avant son ajout : on utilise alors date_creation.
    date_publication: datetime | None = None
    date_suppression: datetime | None = None

    playlist_links: List["PlaylistMusique"] = Relationship(back_populates="musique")
    liked_links: List["LikedMusique"] = Relationship(back_populates="musique")
    history_links: List["ListenHistory"] = Relationship(back_populates="musique")

    vedette_link: Optional["Vedette"] = Relationship(back_populates="musique")


class Vedette(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    musique_id: int = Field(foreign_key="musique.id")

    musique: Optional[Musique] = Relationship(back_populates="vedette_link")


class Notification(SQLModel, table=True):
    """
    Rappel pour les comptes administrateurs (visible dans la modération).
    `cle` est unique : une même notification n'est créée qu'une fois (ex. « intv-desactivation-2027 »).
    """
    id: int | None = Field(default=None, primary_key=True)
    cle: str = Field(index=True, unique=True)
    titre: str
    message: str
    # Action proposée par un bouton (ex. « reactiver-org:2 ») ; None = simple rappel
    action: str | None = Field(default=None)
    action_libelle: str | None = Field(default=None)
    date_creation: datetime = Field(default_factory=utc_now)
    date_traitement: datetime | None = Field(default=None)


# --- TABLES DE LIAISON (Relations Many-to-Many) ---


class PlaylistMusique(SQLModel, table=True):
    playlist_id: int = Field(foreign_key="playlist.id", primary_key=True)
    musique_id: int = Field(foreign_key="musique.id", primary_key=True)

    playlist: Optional["Playlist"] = Relationship(back_populates="musique_links")
    musique: Optional[Musique] = Relationship(back_populates="playlist_links")


class Playlist(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nom: str

    user_id: int = Field(foreign_key="user.id")
    user: Optional[User] = Relationship(back_populates="playlists")

    musique_links: Optional[List[PlaylistMusique]] = Relationship(
        back_populates="playlist"
    )


class LikedMusique(SQLModel, table=True):
    user_id: int = Field(foreign_key="user.id", primary_key=True)
    musique_id: int = Field(foreign_key="musique.id", primary_key=True)

    user: Optional[User] = Relationship(back_populates="liked_musiques")
    musique: Optional[Musique] = Relationship(back_populates="liked_links")


class ListenHistory(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    musique_id: int = Field(foreign_key="musique.id")
    timestamp: datetime = Field(default_factory=utc_now)

    user: Optional[User] = Relationship(back_populates="listen_history")
    musique: Optional[Musique] = Relationship(back_populates="history_links")


class EcouteEnCours(SQLModel, table=True):
    """
    Ticket d'une écoute commencée par un compte MiNET (un seul à la fois par personne).
    La vue n'est comptée qu'au retour du ticket, si le temps réellement écoulé le permet.
    """

    id: str = Field(primary_key=True)  # jeton aléatoire, à usage unique
    user_id: int = Field(foreign_key="user.id", unique=True)
    musique_id: int = Field(foreign_key="musique.id", index=True)
    debut: datetime = Field(default_factory=utc_now)


class Signalement(SQLModel, table=True):
    """Son signalé par un utilisateur (un signalement par personne et par son)."""

    user_id: int = Field(foreign_key="user.id", primary_key=True)
    musique_id: int = Field(foreign_key="musique.id", primary_key=True)
    motif: str
    commentaire: str | None = None
    date: datetime = Field(default_factory=utc_now)

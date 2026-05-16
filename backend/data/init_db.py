from sqlmodel import SQLModel, Session, create_engine
from models.models import (
    Organisation,
    Musique,
    User,
    Vedette,
    TypeOrganisation,
    StatutMusique,
    LikedMusique,
    Playlist,
    PlaylistMusique,
)

# Configuration SQLite
sqlite_file_name = "spotifint.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
engine = create_engine(sqlite_url, echo=True)


def reset_db():
    print("🗑️ Suppression de l'ancienne base...")
    SQLModel.metadata.drop_all(engine)
    print("🔨 Création des nouvelles tables...")
    SQLModel.metadata.create_all(engine)


def seed_data():
    with Session(engine) as session:
        print("🌱 Injection des données de test...")

        # --- 1. UTILISATEURS ---
        alexandra = User(id=1, username_minet="bert_a", admin=True)
        nathan = User(id=2, username_minet="dupont_n", admin=False)

        # --- 2. ORGANISATIONS ---
        bde = Organisation(
            id=1,
            nom="BDE",
            type=TypeOrganisation.association,
            logo="/logos/bde.png",
            status="public",
        )
        intv = Organisation(
            id=2,
            nom="INTv",
            type=TypeOrganisation.association,
            logo="/logos/intv.png",
            status="public",
        )
        asint = Organisation(
            id=3,
            nom="ASINT",
            type=TypeOrganisation.association,
            logo="/logos/asint.svg",
            status="public",
        )
        bda = Organisation(
            id=4,
            nom="BDA",
            type=TypeOrganisation.association,
            logo="/logos/bda.png",
            status="public",
        )
        minet = Organisation(
            id=5,
            nom="MiNET",
            type=TypeOrganisation.association,
            logo="/logos/minet_noir.png",
            status="public",
        )

        # Clubs et Listes (liés au BDE ou INTv)
        lycan = Organisation(
            id=6,
            nom="Lycan",
            type=TypeOrganisation.liste,
            parent=bde,
            logo="/logos/lycan.png",
            status="public",
        )
        bpm = Organisation(
            id=7,
            nom="BPM",
            type=TypeOrganisation.club,
            parent=intv,
            logo="/logos/bpm.png",
            status="public",
        )

        # --- 3. MUSIQUES ---
        m1 = Musique(
            id=1,
            titre="Lycan dans la nuit",
            organisation_id=6,  # SQLModel va automatiquement extraire l'ID de Lycan
            uploader_id=1,
            audio_url="/mock/audio1.mp3",
            cover="",
            statut=StatutMusique.VALIDEE,
            liked=20,
            vues=1200,
        )

        m2 = Musique(
            id=2,
            titre="Rapportage confidentiel",
            organisation_id=2,
            uploader_id=2,
            audio_url="/mock/audio2.mp3",
            cover="",
            statut=StatutMusique.EN_ATTENTE,
            liked=5,
            vues=450,
        )

        # --- 4. MISE EN VEDETTE ---
        vedette1 = Vedette(musique_id=1)

        # --- 5. EXEMPLES D'INTERACTIONS (Likes & Playlists) ---
        # Alexandra like la musique de BPM
        like1 = LikedMusique(user_id=1, musique_id=1)

        # Création d'une playlist
        playlist_electro = Playlist(nom="Electro du moment", user_id=1)
        lien_playlist = PlaylistMusique(playlist_id=1, musique_id=1)

        # --- 6. SAUVEGARDE EN BASE ---
        session.add_all(
            [
                alexandra,
                nathan,
                bde,
                intv,
                asint,
                bda,
                minet,
                lycan,
                bpm,
                m1,
                m2,
                vedette1,
                like1,
                playlist_electro,
                lien_playlist,
            ]
        )

        session.commit()
        print("✅ Base de données initialisée avec succès dans 'spotifint.db' !")


if __name__ == "__main__":
    reset_db()
    seed_data()

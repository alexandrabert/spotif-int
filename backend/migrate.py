from sqlmodel import Session, select
from core.db import init_db, engine

from models.models import (
    Organisation,
    User,
    Musique,
    StatutMusique,
    StatutOrganisation,
    TypeOrganisation,
)
from data.seed_data import CATEGORIES_DATA, MUSIQUES_PAR_CATEGORIE

def migrate_database():
    init_db()
    with Session(engine) as session:
        # 1. Créer ou récupérer l'admin
        admin_user = session.exec(select(User).where(User.username_minet == "admin")).first()
        if not admin_user:
            admin_user = User(username_minet="admin", admin=True)
            session.add(admin_user)
            session.commit()

        # 2. Gérer les organisations
        orgs_by_id = {}
        for org_id_key, org_data in CATEGORIES_DATA.items():
            display_name = (org_data.get("displayName") or org_data.get("nom") or str(org_id_key))
            org = session.exec(select(Organisation).where(Organisation.nom == display_name)).first()
            if not org:
                org = Organisation(
                    nom=display_name,
                    color=org_data.get("color"),
                    type=TypeOrganisation.association,
                    status=StatutOrganisation.PUBLIC,
                )
                session.add(org)
                session.commit()
                session.refresh(org)
            orgs_by_id[org_id_key] = org.id

        # 3. Gérer les utilisateurs (auteurs) et les musiques
        users_by_name = {}
        for category_id, musiques in MUSIQUES_PAR_CATEGORIE.items():
            org_id = orgs_by_id.get(category_id)
            if not org_id:
                continue

            for musique_data in musiques:
                auteur_name = musique_data["auteur"]

                # Utilisateur (Auteur)
                if auteur_name not in users_by_name:
                    user = session.exec(select(User).where(User.username_minet == auteur_name)).first()
                    if not user:
                        user = User(username_minet=auteur_name, admin=False)
                        session.add(user)
                        session.commit()
                        session.refresh(user)
                    users_by_name[auteur_name] = user.id

                # Musique
                existing_musique = session.exec(
                    select(Musique).where(
                        Musique.titre == musique_data["titre"],
                        Musique.organisation_id == org_id
                    )
                ).first()

                if not existing_musique:
                    musique = Musique(
                        titre=musique_data["titre"],
                        organisation_id=org_id,
                        audio_url=musique_data.get("lien") or "",
                        lien_ext=musique_data.get("lien"),
                        status=StatutMusique.VALIDEE,
                        uploader_id=users_by_name[auteur_name],
                    )
                    session.add(musique)

        session.commit()
        print("✅ Base de données migrée avec succès sans la recréer !")

if __name__ == "__main__":
    migrate_database()
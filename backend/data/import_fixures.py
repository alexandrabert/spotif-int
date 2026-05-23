import json
import os
import sys
from datetime import datetime

# Ajout du dossier parent au path pour trouver 'models'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlmodel import Session, create_engine, SQLModel
from models.models import User, Organisation, Musique, Vedette

def create_db_and_tables(engine):
    """Crée le fichier SQLite et les tables si elles n'existent pas"""
    print("Création de la base de données et des tables...")
    SQLModel.metadata.create_all(engine)

def seed_db_from_json(engine, json_filepath):
    """Lit le fichier JSON et insère les données dans la base"""
    if not os.path.exists(json_filepath):
        print(f"❌ Erreur : Le fichier '{json_filepath}' est introuvable.")
        return

    print(f"Lecture des données depuis {json_filepath}...")
    with open(json_filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Fonction utilitaire pour convertir les strings ISO en datetime Python
    def parse_date(date_str):
        if not date_str:
            return None
        # Remplace le 'Z' par '+00:00' pour Python
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))

    with Session(engine) as session:
        # 1. Importation des Utilisateurs
        if "users" in data:
            print(f"Importation de {len(data['users'])} utilisateurs...")
            for user_data in data["users"]:
                session.add(User(**user_data))
            session.commit()

        # 2. Importation des Organisations
        if "organisations" in data:
            print(f"Importation de {len(data['organisations'])} organisations...")
            for org_data in data["organisations"]:
                if "date_creation" in org_data:
                    org_data["date_creation"] = parse_date(org_data["date_creation"])
                if "date_suppression" in org_data:
                    org_data["date_suppression"] = parse_date(org_data["date_suppression"])
                
                session.add(Organisation(**org_data))
            session.commit()

        # 3. Importation des Musiques
        if "musiques" in data:
            print(f"Importation de {len(data['musiques'])} musiques...")
            for musique_data in data["musiques"]:
                if "date_creation" in musique_data:
                    musique_data["date_creation"] = parse_date(musique_data["date_creation"])
                if "date_suppression" in musique_data:
                    musique_data["date_suppression"] = parse_date(musique_data["date_suppression"])
                
                session.add(Musique(**musique_data))
            session.commit()
        
        if "vedettes" in data:
            print(f"Importation de {len(data['vedettes'])} vedettes...")
            for vedette_data in data["vedettes"]:
                session.add(Vedette(**vedette_data))
            session.commit()

    print("✅ Données insérées avec succès dans database.db !")

if __name__ == "__main__":
    sqlite_file_name = "database.db"
    
    # ON SUPPRIME L'ANCIENNE BASE POUR REPARTIR À ZÉRO
    if os.path.exists(sqlite_file_name):
        os.remove(sqlite_file_name)
        print(f"🗑️  Ancienne base '{sqlite_file_name}' supprimée.")

    sqlite_url = f"sqlite:///{sqlite_file_name}"
    
    engine = create_engine(sqlite_url)
    
    create_db_and_tables(engine)
    seed_db_from_json(engine, "fixtures.json")
from fastapi import FastAPI
#from .database import create_db_and_tables
from .models import engine, Musique, Playlist, LikedMusique, ListenHistory, Vedette, StatutMusique
from .youtube_utils import download_youtube_audio
from fastapi import BackgroundTasks, HTTPException
from sqlmodel import Session
from fastapi import APIRouter
from fastapi.staticfiles import StaticFiles


app = FastAPI(title="Spotif'INT API")
router = APIRouter()

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
def on_startup():
    # create_db_and_tables()
    pass

def process_video_import(url: str, organisation_id: int):
    with Session(engine) as session:
        try:
            # Téléchargement
            data = download_youtube_audio(url)
            
            # Création de l'entrée en base de données
            nouvelle_musique = Musique(
                titre=data["title"],
                audio_url=data["file_path"],
                cover=data["thumbnail"],
                organisation_id=organisation_id,
                uploader_id=1,  # TODO: À définir selon l'utilisateur authentifié
                statut=StatutMusique.EN_ATTENTE # Ou "en_attente" selon ton workflow de modération
            )
            
            session.add(nouvelle_musique)
            session.commit()
            print(f"✅ Import terminé : {data['title']}")
            
        except Exception as e:
            print(f"❌ Erreur lors de l'import : {e}")

@router.post("/import-yt/")
async def import_from_youtube(url: str, organisation_id: int, background_tasks: BackgroundTasks):
    # Validation basique
    if "youtube.com" not in url and "youtu.be" not in url:
        raise HTTPException(status_code=400, detail="URL YouTube invalide")
    
    # Lancer la tâche en arrière-plan
    background_tasks.add_task(process_video_import, url, organisation_id)
    
    return {"message": "Importation lancée en arrière-plan. La musique apparaîtra bientôt."}

@app.get("/")
def read_root():
    return {"message": "Bienvenue sur l'API Spotif'INT"}
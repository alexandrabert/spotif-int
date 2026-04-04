from fastapi import FastAPI
from .database import create_db_and_tables

app = FastAPI(title="Spotif'INT API")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
def read_root():
    return {"message": "Bienvenue sur l'API Spotif'INT"}
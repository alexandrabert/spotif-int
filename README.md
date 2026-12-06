# Lancer le frontend + le backend (depuis la racine du projet)
    npm install        # la première fois seulement
    npm run dev

    source spotifint-env/bin/activate
    
# Frontend :
    npm run dev

# Backend : 
    uvicorn main:app --reload

## Formater le code (aligne proprement tout ton texte)
    uv run ruff format .

## Vérifier les erreurs de syntaxe (variables non utilisées, imports manquants...)
    uv run ruff check . --fix

## Vérifier les erreurs de types (comme celles de tout à l'heure)
    uv run pyright

# Requirements : 
    pip install -r requirements.txt

# Production (Docker)
Configuration du serveur : copier `.env.production.example` en `.env` et le remplir, puis :

    docker compose pull && docker compose up -d

Tester la stack de production en local (images construites sur place) :

    docker compose -f docker-compose.yml -f docker-compose.local.yml up --build
    # → https://localhost:8443 (certificat auto-signé)

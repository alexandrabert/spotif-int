    
    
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
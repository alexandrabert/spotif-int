    source spotifint-env/bin/activate
    
    Frontend : npm run dev

    Backend : uvicorn main:app --reload
# 1. Formater le code (aligne proprement tout ton texte)
uv run ruff format .

# 2. Vérifier les erreurs de syntaxe (variables non utilisées, imports manquants...)
uv run ruff check . --fix

# 3. Vérifier les erreurs de types (comme celles de tout à l'heure)
uv run pyright

    Requirements : pip install -r requirements.txt
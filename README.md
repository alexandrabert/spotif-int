# Spotif'INT

Les musiques des assos, clubs et listes de Télécom SudParis et IMT-BS.
Backend FastAPI (Python 3.15) + frontend Vue 3 (TypeScript).

Documentation complète (installation, téléphone, architecture) : [gestion_projet/README_APP.md](gestion_projet/README_APP.md)

## Première installation
Prérequis : [uv](https://docs.astral.sh/uv/), Node 26, ffmpeg.

    uv sync
    npm install
    npm --prefix frontend install
    cp backend/.env.example backend/.env          # puis le compléter (Keycloak MiNET…)
    cp frontend/.env.example frontend/.env.local
    npm run dev                                   # → http://localhost:5173

## Relancer
    git pull
    uv sync && npm install && npm --prefix frontend install   # si des dépendances ont changé
    npm run dev                                   # backend (8000) + frontend (5173)

Un seul côté : `npm run dev:back` ou `npm run dev:front`.

## Sur un téléphone Android en USB-C
Il faut avoir activé le débogage USB sur le téléphone (voir la doc complète).

    adb devices                    # le téléphone doit apparaître avec « device »
    adb reverse tcp:5173 tcp:5173  # après chaque rebranchement

Puis ouvrir http://localhost:5173 sur le téléphone.

## Tests et vérifications
    npm test                       # pytest + types et vitest du frontend
    uv run ruff check . --fix      # erreurs Python (imports inutiles…)
    uv run pyright                 # types Python
    npm --prefix frontend run lint # eslint + oxlint

## Production (Docker)
Sur le serveur, copier `.env.production.example` en `.env` et le remplir, puis :

    docker compose pull && docker compose up -d

Tester la stack de production en local (images construites sur place) :

    docker compose -f docker-compose.yml -f docker-compose.local.yml up --build
    # → https://localhost:8443 (certificat auto-signé)


Organisations des clubs et asso à l'INT
(mandat =  1 nom chaque année)
- BDE
    |- Listes - liste (2: liste) -> Liste et mandat (1: liste, 1: mandat)
    |- INTv - club (1: mandat)
    |- AbsINThe -club (1: mandat)
    |- BPM - club (1: mandat)
- ASINT
    |- Listes - liste (2: liste) -> Liste et mandat (1: liste, 1: mandat)
- Minet
    | - Mandat (1: mandat)
- BDA
    | - Mandat (1: mandat)
    
    
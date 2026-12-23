# SpotifINT — Récapitulatif de l'application

## Objectif
- Application web (installable sur téléphone) pour écouter et partager les musiques des assos, clubs et listes de Télécom SudParis et IMT-BS.
- Utilisateurs : visiteurs (écoute sans compte), étudiants connectés avec leur compte MiNET (likes, playlists, propositions de musiques), admins (modération).
- Stack : backend Python (FastAPI, SQLite), frontend Vue 3 + TypeScript (Pinia, Tailwind), nginx en production.
- Pont : le frontend appelle l'API du backend et lit les fichiers audio et images qu'il sert.

## Lancer l'application

Prérequis : [uv](https://docs.astral.sh/uv/) (installe Python 3.15 tout seul), Node 26, ffmpeg (`sudo apt install ffmpeg`).

### Première installation
Depuis la racine du projet :

```bash
uv sync                        # dépendances Python (dans .venv à la racine)
npm install                    # outils de la racine (lancer back + front ensemble)
npm --prefix frontend install  # dépendances du frontend
cp backend/.env.example backend/.env           # puis le compléter (Keycloak MiNET…)
cp frontend/.env.example frontend/.env.local
npm run dev
```

Ouvrir http://localhost:5173. Au premier lancement, la base de démonstration est créée dans `backend/data/database.db` à partir de `backend/data/fixtures.json`.

### Relancer (installation déjà faite)
```bash
git pull                       # récupérer les dernières modifications
uv sync && npm install && npm --prefix frontend install   # seulement si des dépendances ont changé (sans risque sinon)
npm run dev
```

- `npm run dev` lance le backend (port 8000) et le frontend (port 5173). Les deux se rechargent à chaque modification de fichier. `Ctrl+C` arrête les deux.
- Pour lancer un seul côté : `npm run dev:back` ou `npm run dev:front`.
- Lancer `uv sync` pendant que `npm run dev` tourne peut faire planter le backend. Arrêter `npm run dev`, faire `uv sync`, puis relancer.
- La base et les fichiers envoyés sont gardés d'un lancement à l'autre. Les nouvelles colonnes et organisations sont ajoutées automatiquement au démarrage.

### Tests et vérifications
```bash
npm test                       # tests backend (pytest) + types et tests du frontend (vitest)
uv run ruff check .            # erreurs Python (imports inutiles, etc.)
uv run pyright                 # types Python
npm --prefix frontend run lint # eslint + oxlint
```

### Sur un téléphone Android branché en USB-C
Le téléphone ouvre le site du PC par le câble. La connexion MiNET fonctionne, car l'adresse reste `localhost`.

**Première fois**
1. Sur le téléphone :
   - Paramètres → À propos du téléphone → appuyer 7 fois sur « Numéro de build » pour activer les options pour les développeurs ;
   - Paramètres → Système → Options pour les développeurs → activer **Débogage USB** ;
   - laisser le **partage de connexion USB désactivé** : sinon adb ne voit pas le téléphone.
2. Sur le PC : `sudo apt install adb`
3. Brancher le câble et accepter « Autoriser le débogage USB ? » sur le téléphone (cocher « Toujours autoriser »).
4. Suivre les étapes de « Relancer sur le téléphone » ci-dessous.
5. Pour avoir le plein écran sans barre d'adresse : dans Chrome, menu ⋮ → **Ajouter à l'écran d'accueil** → Installer.

**Relancer sur le téléphone**
```bash
npm run dev                    # si ce n'est pas déjà lancé
adb devices                    # le téléphone doit apparaître avec « device »
adb reverse tcp:5173 tcp:5173  # à refaire après chaque rebranchement du câble
```
Ensuite, ouvrir **http://localhost:5173** dans Chrome, ou l'icône Spotif'INT si elle est installée.

- « unauthorized » dans `adb devices` : accepter la fenêtre sur le téléphone, ou débrancher puis rebrancher.
- « no devices » : vérifier que le débogage USB est activé et que le partage de connexion USB est coupé.
- L'application installée ne marche que si le PC est branché et que `npm run dev` tourne.

### Stack de production en local (Docker)
```bash
docker compose -f docker-compose.yml -f docker-compose.local.yml up --build
```
Ouvrir https://localhost:8443. Le certificat est auto-signé : accepter l'avertissement du navigateur.

## Architecture (vue d'ensemble)
- `backend/` : API FastAPI, base SQLite, traitement des fichiers.
- `frontend/` : application Vue, et sa configuration nginx de production (`frontend/nginx/`).
- `docker-compose.yml` : stack de production (images backend et web).
- `gestion_projet/` : documentation, slides, `TODO.md`.
- Séparation des responsabilités : le backend gère les données, l'authentification et les fichiers ; le frontend gère l'interface, la lecture audio et l'état.
- Pont : des routes REST et des URLs de médias relient chaque action de l'interface au backend.

## Backend
- Point d'entrée : `backend/main.py`.
- `api/` : routes (`sons`, `organisations`, `playlist`, `user`, `signalements`, `notifications`, `auth`).
- `models/` : tables SQLModel (utilisateurs, musiques, organisations, playlists, likes, signalements).
- `core/` :
  - `db.py` : création de la base, migrations automatiques au démarrage, chargement des fixtures ;
  - `auth.py` : vérification des jetons MiNET et rôle admin.
- `services/` :
  - `uploads.py` : enregistrement sécurisé des fichiers ;
  - `download_queue.py` : téléchargement YouTube/SoundCloud en MP3, et normalisation du volume ;
  - `image_processor.py` : covers recadrées en WebP ;
  - `organisations.py` : règles de rattachement des organisations ;
  - `notifications.py` : rappels annuels pour les admins.
- Les tâches de fond (téléchargements, normalisation) ne tournent que dans un seul processus (`services/background_leader.py`).
- Pont : le backend enregistre les informations en base, écrit les fichiers dans `media/uploads/` et renvoie leurs chemins au frontend.

## Frontend
- Framework : Vue 3 + TypeScript (`frontend/src`), Tailwind 4, application installable (`public/manifest.webmanifest`).
- Pages (`views/`) :
  - Accueil (vedettes et derniers ajouts) ;
  - Catégories ;
  - Aléatoire ;
  - Ajouter une musique ;
  - Profil, avec les playlists et la modération pour les admins.
- Composants :
  - lecteur (mini lecteur et plein écran) ;
  - lignes de musique avec menu ⋮ (« Lire après », playlists, signaler) ;
  - sélecteur d'organisation.
- État (`stores/`) :
  - `musics.ts` : lecteur et file de lecture ;
  - `user.ts` : session ;
  - `playlists.ts`, `likes.ts`.
- Pont : le frontend appelle l'API avec le jeton de connexion et lit l'audio dans un élément `<audio>`.

## Données & Stockage
- Base SQLite :
  - en dev : `backend/data/database.db` ;
  - en production : le volume Docker `db`.
- Fichiers :

| Dossier | Contenu | Dans git ? |
|---|---|---|
| `backend/media/seeds/` | Musiques de démonstration (utilisées par les fixtures et les tests) | Oui |
| `backend/media/uploads/audio`, `covers`, `logos` | Fichiers envoyés ou téléchargés | Non : volume Docker `uploads` en production, à sauvegarder |
| `frontend/public/logos/` | Logos de base des assos, clubs et listes | Oui |

- Un son validé dont le fichier a disparu est retéléchargé automatiquement depuis son lien YouTube ou SoundCloud.
- Pont : la base enregistre les chemins des fichiers, et le frontend les affiche à partir de ces chemins.

## Organisations
Les associations et les clubs restent d'une année sur l'autre. Les listes et les mandats changent de nom chaque année : ils sont rattachés à leur asso ou à leur club.

| Rattachée à | Type | Logo | Exemple |
|---|---|---|---|
| Aucune | asso | Oui | BDE et Listes, ASINT, MiNET |
| Aucune ou une asso | club | Oui | INTv, BPM, Absinthe (clubs du BDE) |
| Une asso | liste de campagne : 2 listes s'affrontent chaque année (BDE, ASINT) | Oui | Hypnøs |
| Une asso | mandat : la liste élue le devient (« Élire » dans la modération) | Oui | Irkall, Lycan |
| INTv | crew : le mandat de l'année d'INTv | Non : cité comme auteur, avec le logo d'INTv | Pinia Crewlada |
| Un autre club | mandat de l'année | Non : cité comme auteur, avec le logo du club | |

- Les clubs qui ne font pas de musique (ceux de MiNET ou de l'ASINT) ne sont pas ajoutés.
- Vedettes : si les deux dernières musiques publiées viennent de listes ou de mandats d'asso (campagne BDE ou ASINT), les deux sont en vedette.
- Les admins ajoutent les organisations, changent les logos et élisent les listes depuis Profil → Modération → « Clubs & Assos ».

## Flux média
- **Proposition** : l'utilisateur envoie un lien YouTube/SoundCloud ou un fichier (mp3, wav, mp4, mkv…, 30 Mo max), avec une cover facultative.
- **Modération** : un admin écoute la musique et la valide ou la refuse.
- **Traitement** : les liens sont convertis en MP3, et le volume de chaque son est normalisé à -14 LUFS. Les covers sont recadrées en carré et converties en WebP.
- **Diffusion** : en dev, les fichiers sont servis par le backend (`/media/...`) ; en production, directement par nginx.
- **Remplacer le fichier d'un son** : Modération → Modifier → fichier audio. Les autres informations ne changent pas, et l'ancien fichier est supprimé.
- Pont : le traitement se fait en arrière-plan, sans bloquer l'interface.

## Authentification & Autorisation
- Connexion par le Keycloak de MiNET. Le backend fait l'échange de jetons avec son secret ; le navigateur ne voit jamais ce secret.
  1. `GET /auth/login` redirige vers MiNET.
  2. `GET /auth/callback` : le refresh token est rangé dans un cookie HttpOnly.
  3. `POST /auth/refresh` : le frontend reçoit un access token, gardé en mémoire.
  4. `POST /auth/logout` ferme la session.
- Les admins sont reconnus par leur rôle ou leur groupe MiNET.
- « Continuer sans compte » permet d'écouter sans se connecter.
- Pont : la session côté frontend décide de ce que l'interface affiche, et le backend vérifie le jeton à chaque requête.

## APIs & Routes
- `/sons` : vedettes, derniers ajouts, recherche, propositions ; modération pour les admins.
- `/organisations` : catégories, choix du formulaire ; ajout et logos pour les admins.
- `/playlists`, `/users` (likes, profil), `/sons/{id}/signalement` (signaler une musique), `/notifications` (admins), `/auth`.
- Documentation interactive en dev : http://localhost:8000/docs
- Pont : chaque page du frontend correspond à un groupe de routes.

## Développement & Déploiement
- Dev : `npm run dev`. Vite (port 5173) redirige `/api` vers le backend (port 8000).
- Production :
  - `docker compose pull && docker compose up -d` sur le serveur, avec un `.env` copié depuis `.env.production.example` ;
  - nginx (image `web`) sert le site et les fichiers envoyés, et transmet `/api` au backend ;
  - le backend n'est pas exposé directement.
- Pont : la stack locale Docker reproduit la production pour tester avant de déployer.

## Tests & Fixtures
- Tests backend : `backend/tests/`, avec pytest. Ils couvrent les propositions, la modération, les vedettes, les playlists, les organisations, les envois de fichiers, la normalisation et l'authentification.
- Tests frontend : `frontend/src/__tests__/`, avec vitest. Ils couvrent la file de lecture, « Lire après », la page Ajouter et le formulaire d'organisation.
- Fixtures : `backend/data/fixtures.json` (organisations, musiques de démo), chargées au premier lancement.
- Pont : chaque modification se vérifie avec `npm test` avant d'être commitée.

## Exemple de flux utilisateur (end-to-end)
1. Connexion : l'étudiant se connecte avec MiNET, ou continue sans compte.
2. Parcourir : l'accueil affiche les vedettes et les derniers ajouts.
3. Lecture : un clic lance la musique, puis la suite de la liste. « Lire après » ajoute une musique juste après celle en cours.
4. Proposer : l'étudiant ajoute une musique. Un admin la valide, et elle apparaît en vedette.
- Pont : action dans l'interface → appel API → traitement et stockage → mise à jour de l'interface.

## Checklist démo rapide
- Lancer l'application : `npm run dev` (voir « Lancer l'application »).
- Données de démo : chargées automatiquement au premier lancement.
- Scénario de démonstration : connexion → lire une vedette → « Lire après » → proposer une musique → la valider dans la modération.
- Sur téléphone : brancher en USB-C, faire `adb reverse tcp:5173 tcp:5173`, puis ouvrir l'application installée.

## Points à mettre en avant
- Forces :
  - séparation claire entre les informations et les fichiers ;
  - traitement audio automatique (MP3, volume) ;
  - connexion MiNET sécurisée ;
  - tests reproductibles ;
  - application installable sur téléphone.
- Améliorations : voir [TODO.md](TODO.md).
    
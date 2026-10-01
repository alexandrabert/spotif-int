# SpotifINT — Récapitulatif de l'application

## Objectif
- Application web légère pour partager, organiser et diffuser des morceaux audio (playlists, covers, uploads).
- Utilisateurs : auditeurs, contributeurs (uploaders) et modérateurs/admins.
- Stack : backend Python, frontend Vue + TypeScript, nginx pour les médias, fichiers sur disque pour les uploads.
- Pont : le frontend consomme les APIs backend et lit des URLs médias servies par nginx/backend.

## Architecture (vue d'ensemble)
- Monorepo : `backend/`, `frontend/`, `uploads/` (médias), `data/` (fixtures & seeds), `nginx/`.
- Séparation des responsabilités : 
  - backend = données, auth, endpoints médias ; 
  - frontend = UI, lecture audio, état.
- Pont : endpoints REST + URLs médias relient les actions UI aux traitements et au stockage backend.

## Backend
- Langage & entrée : application Python dans `backend/` (routes, modèles, migrations).
- Responsabilités : CRUD utilisateurs/playlists/musiques, gestion des migrations/seed, traitement audio/image via `services/`.
- Modules clés : `api/` (routes), `models/` (DB), `services/` (audio, image, download), `middleware/` (auth/log).
- Sécurité : middleware protégeant les routes (auth tokens/sessions).
- Pont : le backend persiste les métadonnées en base et écrit les fichiers binaires dans `uploads/`, expose les URLs utilisées par le frontend.

## Frontend
- Framework : Vue + TypeScript (`frontend/src`).
- Composants principaux : lecteur (mini/complet), pages playlists, recherche, upload, login.
- État & routing : stores pour musiques/utilisateur (dans `stores/`), `router/` pour navigation.
- Pont : le frontend lance les appels API pour CRUD et utilise les URLs médias pour la lecture dans des éléments `<audio>`.

## Données & Stockage
- Métadonnées : modèles relationnels (utilisateurs, chansons, playlists, organisations).
- Fichiers médias : audio/covers/logos stockés sur le disque (`uploads/` / `static/`) et servis comme assets statiques.
- Pont : les enregistrements DB référencent des chemins/URLs ; le frontend affiche les médias via ces URLs et le backend veille à la cohérence.

## Flux média
- Upload : frontend envoie un fichier → backend valide et traite (transcodage/miniature possible) → fichier sauvegardé → entrée DB créée.
- Diffusion : nginx ou backend fournit l'URL média ; le frontend stream via `<audio>`.
- Pont : le traitement enrichit les métadonnées (durée, cover) sauvegardées en base pour l'UI.

## Authentification & Autorisation
- Flow : vue `Login` → backend retourne token/session → stockage du token côté frontend.
- Rôles : utilisateur normal, uploader, admin/modérateur (vues admin dans `frontend/src/views/admin/`).
- Pont : l'état d'auth côté frontend contrôle l'accès UI et attache le token aux requêtes API.

## APIs & Routes
- Groupes : `users`, `playlists`, `sons` (songs), `organisations` — endpoints CRUD standards.
- Utilisation typique : GET listes, POST upload, PUT mise à jour, DELETE suppression.
- Pont : chaque route correspond à une action ou une page frontend (ex. : page playlist ↔ endpoints playlist).

## Développement & Déploiement
- Local/dev : `docker-compose.yml` + Dockerfile(s) pour exécuter les services en containers.
- Production : `nginx/nginx.conf` en reverse-proxy pour servir static et router vers le backend.
- Pont : `docker-compose` relie frontend, backend et nginx pour reproduire l'environnement de production.

## Tests & Fixtures
- Tests : dossier `tests/` couvre des flux API et logique métier (ex. organisations, update sons).
- Fixtures : `data/fixtures.json` et scripts de seed pour un jeu de données reproductible.
- Pont : seeds + tests permettent de reproduire des démonstrations et valider les comportements UI/API.

## Exemple de flux utilisateur (end-to-end)
1. Login : utilisateur s'authentifie via la vue Login → obtention d'un token.
2. Parcourir : frontend demande les playlists → affiche titres, cover et métadonnées.
3. Lecture : clic sur play → audio stream via l'URL média fournie par nginx/backend.
4. Upload : utilisateur upload un morceau → backend traite/sauve et crée la ligne DB → frontend rafraîchit et affiche le nouveau morceau.
- Pont : UI action → appel API → traitement/storage → mise à jour UI.

## Intégrations & Extensibilité
- Import externe : `services/youtube_utils.py` et downloaders permettent d'importer depuis YouTube ou autres sources.
- Extensions possibles : ajout de transcodage en tâche asynchrone, intégration CDN, indexation pour recherche.
- Pont : ces améliorations touchent surtout le backend/processus sans modifier l'API côté frontend.

## Checklist démo rapide
- Lancer les services :

```bash
docker-compose up
```

- Charger des données de demo : exécuter les scripts de seed dans `data/`.
- Scénario de démonstration : login → lire une playlist → uploader un titre → ouvrir la page de modération.
- Pont : cette démo montre la chaîne complète UI ↔ API ↔ stockage médias.

## Points à mettre en avant /
- Forces : séparation claire métadonnées vs médias, services modulaires de traitement, seeds/tests reproductibles.
- Améliorations : Aller dans fichier `/TODO.md` 

---
Slide 1 — Titre
- SpotifINT: partage et lecture de musique
- Stack: Python backend, Vue+TS frontend, nginx, stockage fichier

---

Slide 2 — Architecture
- Monorepo: `backend/`, `frontend/`, `uploads/`, `data/`, `nginx/`
- Backend = API, auth, traitement médias
- Frontend = UI, player, stores

---

Slide 3 — Flux utilisateur (E2E)
- Login → token
- Lister playlists → afficher métadonnées
- Play → stream depuis URL média
- Upload → traitement → sauvegarde + DB

---

Slide 4 — Backend & Media
- Endpoints CRUD: `users`, `playlists`, `sons`, `organisations`
- Services: audio/image processing, youtube importer
- Stockage: DB pour métadonnées, `uploads/` pour fichiers

---

Slide 5 — Frontend
- Vue composants: MiniPlayer, LecteurComplet, Playlist, Upload
- Stores pour état utilisateur/musiques
- Router mappe pages ↔ endpoints

---

Slide 6 — Déploiement & Dev
- `docker-compose.yml` pour dev/stack local
- `nginx` sert static & médias, reverse-proxy
- Seeds + tests pour démo reproductible

---

Slide 7 — Points forts & améliorations
- Forces: séparation métadonnées vs médias, services modulaires
- Améliorations: transcodage asynchrone, CDN, RBAC fin

---

Slide 8 — Demo rapide
- Lancer: `docker-compose up`
- Charger seeds, ouvrir frontend
- Démo: login → jouer → uploader → modération

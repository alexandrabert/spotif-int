# Il reste quoi à faire ?

Légende : `[x]` fait · `[ ]` à faire · 🔴 urgent · 🟠 important · 🟡 plus tard

---

## 🔴 1. Connexion Keycloak avec les comptes MiNET

Utiliser le serveur Keycloak de MiNET pour l'authentification (OpenID Connect).

### Côté MiNET (à demander à Nicolas R)
- [ ] Obtenir l'URL du Keycloak et le nom du realm
- [ ] Faire créer un client `spotifint` : *public*, *Standard flow* + PKCE (S256)
- [ ] Faire déclarer les *Valid redirect URIs* et *Web origins* (dev : `http://localhost:5173/*`, prod : URL du site)
- [ ] Faire créer le rôle `spotifint-admin` et l'attribuer aux modérateur·ices
- [ ] Vérifier que le token contient `preferred_username`, `given_name`, `family_name`, `email`

### Côté code
- [x] Backend : vérification du JWT (signature JWKS, issuer, expiration, client) — `backend/core/auth.py`
- [x] Backend : création automatique du `User` au premier login (rattachement d'un compte existant jamais lié, par `username_minet`)
- [x] Backend : `keycloak_id` passé en texte (UUID)
- [x] Frontend : `keycloak-js` (login / logout / rafraîchissement du token) — `frontend/src/auth/keycloak.ts`
- [x] Frontend : `apiFetch` qui ajoute le header `Authorization` — `frontend/src/utils/api.ts`
- [x] Frontend : gardes de routes (`/profil`, `/ajouter`, `/playlist` → connecté ; `/moderation` → admin)
- [x] Suppression du profil « Alexandra BERT » en dur et du lien « Accès rapide »
- [ ] Remplir `backend/.env` et `frontend/.env.local` (voir les `.env.example`)
- [x] Accès admin temporaire (local uniquement, `DEV_ADMIN_TOKEN`) en attendant Keycloak
- [ ] **Retirer l'accès admin temporaire** (`DEV_ADMIN_TOKEN` / `VITE_DEV_ADMIN_TOKEN`) une fois Keycloak en place
- [ ] Tester un vrai login MiNET de bout en bout
- [ ] Vérifier que la partie user fonctionne (nom, playlists, likes, etc.)

## ✅ 1 bis. Données personnelles (RGPD)

- [x] Table `user` minimale : `id`, `keycloak_id`, `username_minet` (nom, prénom, email restent chez MiNET, lus depuis le token)
- [x] Rôle admin lu uniquement depuis Keycloak (`spotifint-admin`), plus stocké en base
- [x] `DELETE /users/me` + bouton « Supprimer mon compte » (likes, playlists, historique effacés ; sons anonymisés)
- [ ] Page « Données personnelles » (quoi, pourquoi, combien de temps, contact)
- [ ] Supprimer automatiquement les comptes inactifs (> 1 an)
- [ ] Vues : compteur anonyme par heure plutôt qu'un historique nominatif (voir section 7)

## ✅ 1 ter. Tenir la charge (testé : 20 utilisateurs simultanés, 0 erreur, ~30 ms médiane avec 4 workers)

- [x] SQLite en mode WAL + `busy_timeout` (lectures pendant les écritures)
- [x] Routes en `def` (pool de threads) au lieu de `async def` bloquantes
- [x] Pool de connexions sans plafond (corrige un interblocage observé sous charge)
- [x] Téléchargements YouTube en arrière-plan, sans doublon (même entre processus)
- [x] Likes atomiques (`liked = liked + 1` en SQL : aucun like perdu)
- [x] Logs en INFO par défaut (`LOG_LEVEL`)
- [x] Docker : `uvicorn --workers 4`
- [x] Frontend : cache des organisations (1 requête par organisation au lieu d'1 par carte)
- [x] En prod : les fichiers envoyés (`/api/media/uploads/`) sont servis directement par nginx

## ✅ 2. Sécuriser les routes de l'API

- [x] `require_admin` sur `PATCH /sons/{id}`, `PATCH /organisations/{id}`, `GET /organisations/all-org`, `GET /users/{id}`
- [x] Playlists accessibles uniquement par leur propriétaire
- [x] CORS limité à l'URL du frontend (`FRONTEND_ORIGINS`)
- [x] Ne renvoyer que les sons `VALIDEE` dans `/sons/organisation/{id}` et `/sons/{id}`
- [x] Valider les fichiers uploadés (type, taille max, pas de SVG brut) et utiliser des noms uniques (UUID)
- [x] Valider les liens externes en parsant le domaine (YouTube / SoundCloud uniquement)

## ✅ 3. Corriger les bugs bloquants

- [x] Déplacer la route `/organisations/parents` **avant** `/{org_id}` (sinon 422 → formulaire d'ajout vide)
- [x] `GET /sons/{id}` : `response_model=Musique` au lieu de `List[Musique]` (erreur 500)
- [x] Chemin de la cover dans `PATCH /sons/{id}` (donne `/covers/media/uploads/...`)
- [x] `PlaylistDetail.vue` appelle `/organisations` et `/sons` qui n'existent pas
- [x] Réparer les tests backend (imports `backend.xxx` vs `core.xxx`) → 33 tests pytest, `npm test`
- [x] Route `/sons/admin/all` pour que la modération voie aussi les sons en attente
- [ ] Supprimer les anciens SVG déjà présents dans `backend/media/uploads/covers/`

## 🟠 4. Le formulaire d'ajout

- [ ] Créer la route `POST /sons` (utilisateur connecté, statut `EN_ATTENTE`, `uploader_id` = utilisateur courant)
- [ ] Lier le formulaire à la base de données (charger les clubs / listes / mandats quand on choisit l'asso)
- [ ] Brancher `handleSubmit` sur l'API (envoi `FormData` avec `apiFetch`)
- [ ] Télécharger l'audio YouTube en tâche de fond (`BackgroundTasks`) pour ne pas bloquer le serveur
- [ ] Corriger le champ année (`type="year"` n'existe pas → `type="number"`)

## 🟠 5. Les likes liés au compte

- [ ] `POST` / `DELETE /sons/{id}/like` protégés par `get_current_user`, enregistrés dans `LikedMusique`
- [ ] Un seul like par utilisateur et par son ; compteur calculé depuis la table
- [ ] Route `GET /users/me/likes` pour initialiser le store `likes.ts` au chargement

## 🟡 6. Les playlists (liées au compte)

- [ ] Playlist « Titres likés » (= les `LikedMusique` de l'utilisateur)
- [ ] Créer / renommer / supprimer une playlist (`POST`, `PATCH`, `DELETE /playlists`)
- [ ] Ajouter / retirer un son d'une playlist
- [ ] Page `PlaylistDetail` branchée sur `GET /playlists/{id}/sons`

## 🟡 7. Les vues

- [ ] Enregistrer les écoutes dans `ListenHistory` (utilisateur connecté)
- [ ] Faire en sorte de compter les vues toutes les heures (agrégation)
- [ ] S'assurer que le compte est correct et pas trop coûteux vu le nombre d'étudiants

## 🟡 8. Déploiement et nettoyage

- [ ] CI GitLab : tests backend + type-check/build frontend à chaque push
- [ ] CD : déploiement automatique (Docker) depuis `master`

- [x] Dockerfile frontend (build Vite servi par nginx, API sous `/api`)
- [x] `docker-compose.yml` de production (images du registre, volumes `/app/data/db` et `/app/media/uploads`, backend non exposé)
- [x] HTTPS Let's Encrypt (certbot + renouvellement auto, certificat auto-signé en attendant)
- [x] `.dockerignore` (ni `.env`, ni base, ni uploads dans les images) + conteneur backend non-root
- [x] `requirements.txt` généré depuis `uv.lock` (mêmes versions partout)
- [ ] Obtenir un nom de domaine public + ports 80/443 ouverts vers le serveur (à voir avec MiNET)
- [ ] Sauvegarde automatique du volume `db` (SQLite)
- [ ] Nettoyer `requirements.txt` (`datetime`, `pyright`, `passlib`, `authlib` inutiles)
- [ ] Supprimer le code mort (`main.py` racine, `stores/counter.ts`, `components/icons/*`, `README_APP copy.md`)
- [ ] Retirer les `print()` / `console.debug` de debug

# Il reste quoi à faire ?

Légende : `[x]` fait · `[ ]` à faire · 🔴 urgent · 🟠 important · 🟡 plus tard

---

## 🔴 1. Connexion Keycloak avec les comptes MiNET

Utiliser le serveur Keycloak de MiNET pour l'authentification (OpenID Connect).

### Côté MiNET (à demander à Nicolas R)
- [x] URL du Keycloak (`https://keycloak.minet.net`) et realm (`MiNET`)
- [x] Client `spotifint` créé (confidentiel, comme celui de portail.minet.net)
- [x] Redirect URI prod : `https://spotifint.minet.net/api/auth/callback` (vérifié : acceptée)
- [x] Récupérer le `CLIENT_SECRET` (à mettre dans `backend/.env`, jamais dans git)
- [x] Faire ajouter la redirect URI de dev `http://localhost:5173/api/auth/callback`
- [x] Admins = groupes `cluster-dev` / `cluster-prod` (plus besoin du rôle `spotifint-admin`)
- [ ] Vérifier que le token contient `preferred_username`, `given_name`, `family_name`

### Côté code
- [x] Backend : vérification du JWT (signature JWKS, issuer, expiration, client) — `backend/core/auth.py`
- [x] Backend : création automatique du `User` au premier login (rattachement d'un compte existant jamais lié, par `username_minet`)
- [x] Backend : `keycloak_id` passé en texte (UUID)
- [x] Backend : connexion côté serveur (client confidentiel) — `backend/api/auth.py`
  (`/auth/login` → Keycloak → `/auth/callback`, refresh token en cookie HttpOnly, `/auth/refresh`, `/auth/logout`)
- [x] Backend : admin = groupe `cluster-dev` / `cluster-prod` (token ou `/userinfo`)
- [x] Frontend : session via le backend, access token en mémoire uniquement — `frontend/src/auth/session.ts`
- [x] Frontend : proxy Vite `/api` → backend (même adresse que le site, comme nginx en prod)
- [x] Frontend : `apiFetch` qui ajoute le header `Authorization` — `frontend/src/utils/api.ts`
- [x] Frontend : gardes de routes (`/profil`, `/ajouter`, `/playlist` → connecté ; `/moderation` → admin)
- [x] Suppression du profil « Alexandra BERT » en dur et du lien « Accès rapide »
- [x] Coller le `CLIENT_SECRET` dans `backend/.env` (le reste est déjà rempli)
- [x] Accès admin temporaire (local uniquement, `DEV_ADMIN_TOKEN`) en attendant Keycloak
- [ ] **Retirer l'accès admin temporaire** (`DEV_ADMIN_TOKEN` / `VITE_DEV_ADMIN_TOKEN`) une fois Keycloak en place
- [x] Tester un vrai login MiNET de bout en bout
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
- [ ] Ajouter les sons mp3 telechargés depuis yt
- [x] Volume normalisé (FFmpeg loudnorm, -14 LUFS, MP3 192k) : au démarrage, après un envoi, un téléchargement ou un remplacement du fichier ; les seeds ne sont jamais modifiés (copie dans uploads) ; `.part` abandonnés nettoyés au démarrage
- [x] Lecteur : un son illisible ou manquant passe au suivant au lieu de bloquer la file

## 🟠 4. Le formulaire d'ajout

- [x] Route `POST /sons` (connecté, toujours `EN_ATTENTE`, `uploader_id` = utilisateur courant, 5 propositions en attente max)
- [x] Source obligatoire : fichier audio ou lien YouTube / SoundCloud (converti en MP3 par yt-dlp)
- [x] Lien vérifié dès l'envoi : privé / supprimé / playlist / direct / > 15 min refusés avec un message clair
- [x] yt-dlp mis à jour (2026.12.6) : l'ancienne version prenait un 403 de YouTube
- [ ] 🟠 Mettre à jour yt-dlp régulièrement en prod (YouTube casse les anciennes versions tous les quelques mois)
- [ ] Modération : signaler les sons validés dont le MP3 n'a pas pu être téléchargé (aujourd'hui : log + nouvel essai au redémarrage)
- [x] Formulaire branché (`/organisations/choix` : toutes les organisations, même sans son ; erreurs affichées ; confirmation)
- [x] Champs « mandat » et « année » retirés (non stockés)
- [x] MP3 (YouTube / SoundCloud) téléchargé **seulement après validation**
- [x] Modération : section « À valider » avec écoute, Valider / Refuser
- [x] Profil : « Mes propositions » avec le statut (`GET /sons/mine`)
- [x] Cover facultative à l'ajout : aperçu, retirer / changer avant l'envoi, message « non modifiable ensuite, demander à un admin »
- [x] Covers recadrées en carré 600 px (plus de bandes blanches), photos de téléphone redressées, images géantes refusées
- [x] Admin : remplacer ou retirer la cover d'un son (l'ancien fichier est supprimé du disque)
- [ ] Préparer la base pour la production : séparer vraies données / fixtures, supprimer les faux comptes
- [ ] Alembic (migrations) avant les premières vraies données
- [x] Hiérarchie des organisations (3 niveaux max) : association › club / liste / mandat, association › club › mandat ; règles vérifiées côté backend (`services/organisations.py`)
- [x] Tag « Mandat » sur la liste BDE gagnante (`organisation.elue`) ; Irkall ajoutée (liste BDE, mandat)
- [x] Formulaire d'ajout et édition admin : association / club avec recherche, puis 2e champ facultatif pour le mandat ou la liste (INTv › Pinia Crewlada, BDE › Irkall)
- [x] Mandats INTv ajoutés : Pinia Crewlada, Crewba Libre (dates à corriger dans les fixtures) ; mandats BPM à ajouter
- [x] Page d'organisation : fil d'Ariane + sous-organisations (clubs, mandats, listes)
- [ ] Créer des organisations depuis la modération (nouvelles listes chaque année) — appliquer `check_hierarchy`, permettre de déplacer le tag « Mandat »
- [x] Modération : supprimer définitivement un son (catalogue, sons à valider, page « Modifier ») : base, fichiers envoyés, likes, playlists, vedettes
- [ ] Supprimer les fichiers des sons refusés (place disque) — possible à la main avec « Supprimer », pas encore automatique

## ✅ 5. Les likes liés au compte

- [x] `PUT` / `DELETE /sons/{id}/like` (connecté), enregistrés dans `LikedMusique`
- [x] Un seul like par utilisateur et par son (clé primaire), double-clic sans effet ; compteur mis à jour dans la même transaction
- [x] `GET /users/me/likes` = playlist « Titres likés » (`/playlist/likes`), chargée au démarrage dans le store `likes.ts`
- [x] Non connecté : le cœur renvoie vers la connexion MiNET
- [x] Suppression de compte : ses likes sont retirés des compteurs
- [ ] Les compteurs des fixtures sont faux (inventés) : à remettre à 0 avec les vraies données
- [ ] Modération : le champ « Likes » modifiable à la main contredit « 1 like par personne » (à retirer ?)

## ✅ 6. Les playlists (liées au compte)

- [x] Playlist « Musiques likées » (= les `LikedMusique` de l'utilisateur)
- [x] Créer / renommer / supprimer une playlist (`POST`, `PATCH`, `DELETE /playlists`) ; nom personnalisé, unique par personne, 60 caractères max
- [x] Ajouter / retirer un son via « ... » (lecteur plein écran sur mobile, mini-lecteur sur ordinateur) ; création d'une playlist depuis ce menu
- [x] Page `PlaylistDetail` branchée sur `GET /playlists/{id}/sons` (titre, nombre de sons, renommer / supprimer) ; carte « Nouvelle playlist » dans le profil
- [x] Chaque liste a sa propre file de lecture (Aléatoire, Accueil, organisation, playlist...) : changer de page ne la remplace plus
- [x] Bug corrigé : un son déjà en cours relancé depuis une playlist gardait l'ancienne file (« suivant » sautait ailleurs)
- [x] Lecteur plein écran refait d'après `Player.png` (répéter, like, ajouter à une playlist, signaler)
- [x] Signalements : motif + précisions, un par personne et par son ; section « Signalés » dans la modération (Supprimer / Modifier / Masquer / Rien à signaler)
- [x] Menu « ⋮ » sur chaque ligne de musique (ajouter à une playlist, signaler)

## ✅ 6 bis. Charte graphique et cohérence des pages

- [x] Couleurs de la charte en classes Tailwind (`bg-bleu`, `text-gris-clair`, `bg-rouge`...) dans `assets/main.css` ; police Inter (sinon Arial), graisse 400 (titres en gras)
- [x] Tailles de texte XL / L / M / S / XS (mobile et ordinateur) dans `assets/common.css` : à ajuster via les variables `--txt-*`
- [x] Survol : -20 % de luminosité, clic : +20 % (règle globale) ; arrondis en `xl`, + padding pour un bloc avec padding
- [x] Composants communs : ligne de musique, panneau du bas, fenêtre de confirmation (remplace `confirm` / `alert`), bouton retour, liste vide, squelettes de chargement, logos
- [x] Vocabulaire : « musique » partout, « titre » = l'intitulé seulement ; « Ajouter une musique », « Modifier »
- [x] Fondu de 0,15 s entre les pages, retour en haut ; marge du bas sur mobile selon le mini-lecteur
- [x] Modération en calque par-dessus le profil (glisser vers le bas pour fermer) ; page de connexion animée (logo 2 s puis boutons)
- [ ] Déposer les nouveaux logos dans `frontend/public/logo` : `LogoSpotifINTFull_noir/blanc.svg`, `LogoSpotifINTIcon.svg`, `LogoSpotifINTTexte_noir/blanc.svg`, `LogoSpotifINTBadge_noir/blanc.svg` (les anciens servent en attendant)
- [ ] Logos des organisations en SVG : ceux qui n'existent qu'en PNG (aquila, astro, hypnos, irkall, lycan...)

## ✅ 6 ter. Notifications des administrateurs

- [x] Rappels automatiques dans la modération (pastille sur le bouton « Modération » du profil) :
  novembre → logos SVG des listes ; juin → INTv masqué automatiquement ; septembre → bouton « Réactiver INTv »
- [ ] Notifications par e-mail / push (aujourd'hui : seulement dans l'application)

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

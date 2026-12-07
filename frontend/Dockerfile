# ---- 1. Build du site (Vite) ----
FROM node:22-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# L'API est servie par le même nginx sous /api → pas de CORS, pas d'URL en dur.
# (La connexion MiNET est gérée par le backend : aucune config Keycloak ici.)
ARG VITE_API_URL=/api
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build-only

# ---- 2. Serveur nginx (site + proxy API + HTTPS) ----
FROM nginx:1.27-alpine

# openssl : certificat temporaire auto-signé tant que Let's Encrypt n'a pas répondu
RUN apk add --no-cache openssl

# Le template est complété au démarrage avec ${DOMAIN} (fonctionnalité de l'image nginx)
COPY nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY nginx/security-headers.conf /etc/nginx/snippets/security-headers.conf
COPY --chmod=755 nginx/15-spotifint-certs.sh /docker-entrypoint.d/15-spotifint-certs.sh

COPY --from=build /app/dist /usr/share/nginx/html

ENV DOMAIN=localhost
EXPOSE 80 443

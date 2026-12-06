#!/bin/sh
# Exécuté par l'image nginx avant le démarrage (dossier /docker-entrypoint.d/).
#
# - Si un certificat Let's Encrypt existe pour $DOMAIN → on l'utilise.
# - Sinon → certificat auto-signé temporaire, pour que nginx puisse démarrer
#   (et servir le challenge HTTP qui permet justement d'obtenir le vrai certificat).
# - En arrière-plan : nginx est rechargé quand le vrai certificat arrive,
#   puis toutes les 6 h pour prendre en compte les renouvellements.
set -eu

DOMAIN="${DOMAIN:-localhost}"
LIVE="/etc/letsencrypt/live/${DOMAIN}"
CERTS="/etc/nginx/certs"
mkdir -p "$CERTS"

use_best_cert() {
    if [ -f "$LIVE/fullchain.pem" ] && [ -f "$LIVE/privkey.pem" ]; then
        ln -sfn "$LIVE/fullchain.pem" "$CERTS/fullchain.pem"
        ln -sfn "$LIVE/privkey.pem" "$CERTS/privkey.pem"
        return 0
    fi
    if [ ! -f "$CERTS/selfsigned.crt" ]; then
        openssl req -x509 -nodes -newkey rsa:2048 -days 30 -subj "/CN=${DOMAIN}" \
            -keyout "$CERTS/selfsigned.key" -out "$CERTS/selfsigned.crt" 2>/dev/null
    fi
    ln -sfn "$CERTS/selfsigned.crt" "$CERTS/fullchain.pem"
    ln -sfn "$CERTS/selfsigned.key" "$CERTS/privkey.pem"
    return 1
}

if use_best_cert; then
    echo "[spotifint] Certificat Let's Encrypt utilisé pour ${DOMAIN}"
else
    echo "[spotifint] Pas encore de certificat Let's Encrypt pour ${DOMAIN} : certificat auto-signé temporaire"
fi

(
    minutes=0
    while :; do
        sleep 60
        minutes=$((minutes + 1))
        before="$(readlink "$CERTS/fullchain.pem")"
        use_best_cert || true
        after="$(readlink "$CERTS/fullchain.pem")"
        if [ "$before" != "$after" ] || [ $((minutes % 360)) -eq 0 ]; then
            nginx -s reload 2>/dev/null && echo "[spotifint] nginx rechargé (certificat)"
        fi
    done
) &

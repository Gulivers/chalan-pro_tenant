#!/bin/bash
# Renovación del certificado Staging (stage.jobrhythm.net).
#
# Preferido (wildcard DNS-01) cuando HOSTINGER_API_TOKEN es válido:
#   sudo -E /opt/chalanpro/scripts/renew_stage_cert.sh --dns01
#
# Actual en VPS (HTTP-01 SANs: stage, api.stage, demo.stage):
#   sudo /opt/chalanpro/scripts/renew_stage_cert.sh
#   (también lo hace cron + certbot renew)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DOMAIN="stage.jobrhythm.net"
EMAIL="${STAGING_CERT_EMAIL:-admin@jobrhythm.net}"
MODE="http01"

for arg in "$@"; do
  case "$arg" in
    --dns01) MODE="dns01" ;;
    --force) FORCE=1 ;;
  esac
done

reload_nginx() {
  cd /opt/chalanpro && docker compose exec -T nginx nginx -s reload || docker compose restart nginx
}

if [[ "$MODE" == "dns01" ]]; then
  if [[ -z "${HOSTINGER_API_TOKEN:-}" && -z "${BEARER_TOKEN:-}" ]]; then
    if [[ -f /root/.hostinger-api-token ]]; then
      export HOSTINGER_API_TOKEN
      HOSTINGER_API_TOKEN="$(cat /root/.hostinger-api-token)"
    fi
  fi
  if [[ -z "${HOSTINGER_API_TOKEN:-}" && -z "${BEARER_TOKEN:-}" ]]; then
    echo "DNS-01 requiere HOSTINGER_API_TOKEN válido."
    exit 1
  fi
  echo "[renew-stage-cert] DNS-01 for $DOMAIN + *.$DOMAIN ..."
  sudo -E "$SCRIPT_DIR/renew_wildcard_certbot_auto_domain.sh" --domain "$DOMAIN" --email "$EMAIL"
  exit 0
fi

echo "[renew-stage-cert] HTTP-01 renew cert-name=$DOMAIN ..."
ARGS=(renew --cert-name "$DOMAIN")
if [[ "${FORCE:-0}" == "1" ]]; then
  ARGS=(certonly --webroot -w /var/www/certbot
    -d stage.jobrhythm.net
    -d api.stage.jobrhythm.net
    -d demo.stage.jobrhythm.net
    --cert-name "$DOMAIN"
    --email "$EMAIL"
    --agree-tos --non-interactive --force-renewal)
  certbot "${ARGS[@]}"
else
  certbot renew --cert-name "$DOMAIN" --quiet || certbot renew --cert-name "$DOMAIN"
fi
reload_nginx
echo "[renew-stage-cert] Done."

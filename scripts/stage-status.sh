#!/bin/bash
# Read-only staging status for jragent (invoked via sudo). No arbitrary docker.
set -euo pipefail

STAGE_ROOT="${STAGE_ROOT:-/opt/chalanpro-stage}"
COMPOSE_FILE="${STAGE_ROOT}/docker-compose.staging.yml"
PROJECT="chalanpro_stage"

echo "=== staging compose ps ==="
if [ -f "$COMPOSE_FILE" ]; then
  docker compose -p "$PROJECT" -f "$COMPOSE_FILE" ps || true
else
  echo "missing $COMPOSE_FILE"
fi

echo
echo "=== health curls ==="
curl -sS -o /dev/null -w "prod_api=%{http_code}\n" https://api.jobrhythm.net/api/health/ || echo "prod_api=err"
curl -sS -o /dev/null -w "stage_api=%{http_code}\n" https://api.stage.jobrhythm.net/api/health/ || echo "stage_api=err"
curl -sS -o /dev/null -w "stage_spa=%{http_code}\n" https://stage.jobrhythm.net/ || echo "stage_spa=err"

echo
echo "=== memory ==="
free -h | head -2
echo
echo "=== load ==="
uptime

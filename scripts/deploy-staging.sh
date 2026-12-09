#!/bin/bash
# Deploy JobRhythm Staging from branch develop (default).
# Uso: sudo /opt/chalanpro-stage/scripts/deploy-staging.sh [--no-pull] [--no-build] [--no-migrate]
set -euo pipefail

STAGE_ROOT="${STAGE_ROOT:-/opt/chalanpro-stage}"
COMPOSE_FILE="${STAGE_ROOT}/docker-compose.staging.yml"
PROJECT="chalanpro_stage"
DEPLOY_BRANCH="${DEPLOY_BRANCH:-develop}"
LOG_PREFIX="[deploy-staging]"

DO_PULL=1
DO_BUILD=1
DO_MIGRATE=1
for arg in "$@"; do
  case "$arg" in
    --no-pull) DO_PULL=0 ;;
    --no-build) DO_BUILD=0 ;;
    --no-migrate) DO_MIGRATE=0 ;;
  esac
done

cd "$STAGE_ROOT"

if [ ! -f "$COMPOSE_FILE" ]; then
  echo "$LOG_PREFIX ERROR: missing $COMPOSE_FILE"
  exit 1
fi

echo "$LOG_PREFIX Start — $(date -Iseconds) branch=$DEPLOY_BRANCH"

docker network create jr_proxy 2>/dev/null || true

if [ "$DO_PULL" -eq 1 ]; then
  echo "$LOG_PREFIX git fetch/checkout/pull $DEPLOY_BRANCH..."
  git fetch origin
  git checkout "$DEPLOY_BRANCH"
  git pull origin "$DEPLOY_BRANCH"
fi

if [ "$DO_BUILD" -eq 1 ]; then
  echo "$LOG_PREFIX Building backend + frontend (may spike CPU/RAM)..."
  docker compose -p "$PROJECT" -f "$COMPOSE_FILE" build backend frontend
fi

echo "$LOG_PREFIX Up postgres + redis..."
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" up -d postgres redis
sleep 12

echo "$LOG_PREFIX Up backend (Daphne x1)..."
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" up -d backend

if [ "$DO_MIGRATE" -eq 1 ]; then
  echo "$LOG_PREFIX migrate_schemas..."
  docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T backend python manage.py migrate_schemas
else
  echo "$LOG_PREFIX skip migrate (--no-migrate)"
fi

docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T backend python manage.py collectstatic --noinput || true

echo "$LOG_PREFIX Up frontend..."
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" up -d frontend
echo "$LOG_PREFIX Waiting for frontend build copy (45s)..."
sleep 45

git rev-parse HEAD > "$STAGE_ROOT/STAGING_VERSION"
echo "$LOG_PREFIX Deployed $(cat "$STAGE_ROOT/STAGING_VERSION")"
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" ps
echo "$LOG_PREFIX Ensure prod Nginx is on jr_proxy and staging.conf is loaded."
echo "$LOG_PREFIX Finished — $(date -Iseconds)"

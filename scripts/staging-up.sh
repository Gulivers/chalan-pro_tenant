#!/bin/bash
# Start JobRhythm Staging (light). Safe for prod: separate compose project.
# Uso: sudo /opt/chalanpro-stage/scripts/staging-up.sh
set -euo pipefail

STAGE_ROOT="${STAGE_ROOT:-/opt/chalanpro-stage}"
COMPOSE_FILE="${STAGE_ROOT}/docker-compose.staging.yml"
PROJECT="chalanpro_stage"
LOG_PREFIX="[staging-up]"

cd "$STAGE_ROOT"

if [ ! -f "$COMPOSE_FILE" ]; then
  echo "$LOG_PREFIX ERROR: missing $COMPOSE_FILE"
  exit 1
fi
if [ ! -f "$STAGE_ROOT/envs/backend.staging.env" ] || [ ! -f "$STAGE_ROOT/envs/postgres.staging.env" ]; then
  echo "$LOG_PREFIX ERROR: create envs/backend.staging.env and envs/postgres.staging.env from *.example.env"
  exit 1
fi

echo "$LOG_PREFIX Ensuring external network jr_proxy..."
docker network create jr_proxy 2>/dev/null || true

echo "$LOG_PREFIX Starting staging stack (project=$PROJECT)..."
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" up -d postgres redis
sleep 8
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" up -d backend
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" up -d frontend

git rev-parse HEAD > "$STAGE_ROOT/STAGING_VERSION" 2>/dev/null || true
echo "$LOG_PREFIX Staging up — $(date -Iseconds)"
echo "$LOG_PREFIX Commit: $(cat "$STAGE_ROOT/STAGING_VERSION" 2>/dev/null || echo unknown)"
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" ps

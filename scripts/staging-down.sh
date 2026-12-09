#!/bin/bash
# Stop JobRhythm Staging without touching production.
# Uso: sudo /opt/chalanpro-stage/scripts/staging-down.sh [--volumes]
#   --volumes  also removes stage Docker volumes (destructive for stage DB/media)
set -euo pipefail

STAGE_ROOT="${STAGE_ROOT:-/opt/chalanpro-stage}"
COMPOSE_FILE="${STAGE_ROOT}/docker-compose.staging.yml"
PROJECT="chalanpro_stage"
LOG_PREFIX="[staging-down]"
REMOVE_VOLUMES=0

for arg in "$@"; do
  case "$arg" in
    --volumes) REMOVE_VOLUMES=1 ;;
  esac
done

cd "$STAGE_ROOT"

echo "$LOG_PREFIX Stopping staging (project=$PROJECT)..."
if [ "$REMOVE_VOLUMES" -eq 1 ]; then
  docker compose -p "$PROJECT" -f "$COMPOSE_FILE" down -v
  echo "$LOG_PREFIX Volumes removed."
else
  docker compose -p "$PROJECT" -f "$COMPOSE_FILE" down
  echo "$LOG_PREFIX Containers stopped; volumes kept."
fi

echo "$LOG_PREFIX Done — $(date -Iseconds). Production untouched."

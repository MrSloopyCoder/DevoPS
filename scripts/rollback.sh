#!/bin/bash
# ── Rollback script ────────────────────────────────────────────
# Rolls back to the previous Docker image tag.
#
# Usage:
#   bash scripts/rollback.sh                     # rolls back to previous tag
#   bash scripts/rollback.sh sha-abc1234         # rolls back to specific tag

set -euo pipefail

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

log()   { echo -e "${GREEN}[ROLLBACK]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

TARGET_TAG="${1:-}"

if [ -z "$TARGET_TAG" ]; then
    # Find the second-most-recent image tag
    TARGET_TAG=$(docker images "${DOCKER_HUB_REPO:-expense-tracker}" \
                   --format "{{.Tag}}" | sed -n '2p')
    [ -z "$TARGET_TAG" ] && error "No previous image found to roll back to."
fi

log "Rolling back to tag: $TARGET_TAG"

export APP_VERSION="$TARGET_TAG"
docker-compose -f docker-compose.yml -f docker-compose.prod.yml \
    pull web

docker-compose -f docker-compose.yml -f docker-compose.prod.yml \
    up -d --no-build web

log "Waiting for health check..."
sleep 10

STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/health)
if [ "$STATUS" = "200" ]; then
    log "✅ Rollback successful. App is healthy."
else
    error "❌ Health check failed after rollback. Status: $STATUS"
fi

#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$PROJECT_ROOT"

if [[ ! -f .env ]]; then
  cp .env.example .env
fi

SAFE_NAME="$(basename "$PROJECT_ROOT" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9_-]/-/g')"
PROJECT_HASH="$(printf '%s' "$PROJECT_ROOT" | cksum | awk '{print $1}')"
export COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-catraca-${SAFE_NAME}-${PROJECT_HASH}}"

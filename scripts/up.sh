#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/compose-env.sh"
docker compose build
docker compose up -d
bash "$PROJECT_ROOT/scripts/wait-healthy.sh" db redis web worker beat
echo "Catraca is ready at http://localhost:${WEB_PORT:-8000}"

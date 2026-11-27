#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/compose-env.sh"
docker compose --profile test build tests
docker compose up -d db redis
bash "$PROJECT_ROOT/scripts/wait-healthy.sh" db redis
docker compose run --rm --no-deps tests

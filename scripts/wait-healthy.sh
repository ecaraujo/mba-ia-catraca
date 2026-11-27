#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/compose-env.sh"
services=("$@")

for service in "${services[@]}"; do
  container_id="$(docker compose ps -q "$service")"
  if [[ -z "$container_id" ]]; then
    echo "Service $service has no container." >&2
    exit 1
  fi

  ready=false
  for attempt in $(seq 1 60); do
    status="$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$container_id")"
    if [[ "$status" == "healthy" || "$status" == "running" ]]; then
      echo "$service: $status"
      ready=true
      break
    fi
    if [[ "$status" == "unhealthy" || "$status" == "exited" || "$status" == "dead" ]]; then
      docker compose logs "$service" >&2
      echo "Service $service reached terminal state: $status" >&2
      exit 1
    fi
    sleep 2
  done

  if [[ "$ready" != true ]]; then
    docker compose logs "$service" >&2
    echo "Timed out waiting for $service health." >&2
    exit 1
  fi
done

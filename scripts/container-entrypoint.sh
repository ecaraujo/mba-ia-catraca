#!/usr/bin/env sh
set -eu

uv run python manage.py migrate --noinput
uv run python manage.py seed_local
exec uv run gunicorn config.wsgi:application --bind 0.0.0.0:8000

#!/usr/bin/env bash
# Обновление с GitHub и перезапуск контейнера на VPS.
# Использование (на сервере): ./deploy/pull-and-restart.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

git pull --ff-only origin main
docker compose build --pull
docker compose up -d

docker compose ps
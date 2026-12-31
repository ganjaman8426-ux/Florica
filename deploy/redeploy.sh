#!/usr/bin/env bash
# Redeploy FLORiCa: обновить код, пересобрать и перезапустить службы.
# Запуск (от root): bash deploy/redeploy.sh
set -euo pipefail

DEPLOY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$DEPLOY_DIR")"

echo "=== 1. Обновление кода ==="
cd "$PROJECT_DIR"
git pull origin main

echo "=== 2. Разложение Dockerfile ==="
bash "$DEPLOY_DIR/setup_dockerfiles.sh"

echo "=== 3. Пересборка и перезапуск ==="
cd "$DEPLOY_DIR"
docker compose down
docker compose up -d --build

echo "=== 4. Статус ==="
docker compose ps

echo "Готово. Каталог отвечает на: curl https://florica.md/api/v1/bouquets"

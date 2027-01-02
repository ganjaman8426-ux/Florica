#!/usr/bin/env bash
# FLORiCa — полный деплой одной командой.
# Запуск на сервере (root):  curl -fsSL https://raw.githubusercontent.com/ganjaman8426-ux/Florica/main/deploy/deploy.sh | bash
set -euo pipefail

echo "=== 1. Docker ==="
if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
fi
systemctl enable --now docker
docker --version
docker compose version

echo "=== 2. Код ==="
cd /opt
if [ ! -d florica ]; then
  git clone https://github.com/ganjaman8426-ux/Florica.git florica
fi
cd florica
git pull origin main 2>/dev/null || true

echo "=== 3. Dockerfile ==="
bash deploy/setup_dockerfiles.sh

echo "=== 4. Стоп системного nginx (освободить порт 80) ==="
systemctl stop nginx 2>/dev/null || true
systemctl disable nginx 2>/dev/null || true

echo "=== 5. Сборка и запуск ==="
cd deploy
docker compose down 2>/dev/null || true
docker compose up -d --build

echo "=== 6. Статус ==="
docker compose ps

echo "=== ГОТОВО. Проверка: curl http://localhost/api/v1/bouquets ==="

#!/usr/bin/env bash
# Устанавливает systemd-юнит автозапуска FLORiCa.
# Запуск (от root): bash deploy/install_systemd.sh
set -euo pipefail

DEPLOY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UNIT_SRC="$DEPLOY_DIR/florica.service"
UNIT_DST="/etc/systemd/system/florica.service"

if [ "$(id -u)" -ne 0 ]; then
  echo "Запустите от root: sudo bash $0" >&2
  exit 1
fi

# Подставляем реальный путь deploy-каталога в WorkingDirectory
sed "s#/opt/florica/deploy#$DEPLOY_DIR#g" "$UNIT_SRC" > "$UNIT_DST"

systemctl daemon-reload
systemctl enable florica.service
systemctl start florica.service

echo "Готово. Статус:"
systemctl status florica.service --no-pager

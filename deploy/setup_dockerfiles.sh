#!/usr/bin/env bash
# Копирует универсальный Dockerfile во все сервисы FLORiCa.
# Запуск: bash deploy/setup_dockerfiles.sh  (из корня workspace)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/deploy/Dockerfile.agent"

# Все FastAPI-сервисы (florica_core уже имеет собственный Dockerfile).
SERVICES=(
  flowers_api designer_agent content_manager smm_manager analyst
  community_manager legal_agent economist uiux_designer florica_logistics
  localization_agent procurement_agent b2b_account_manager pr_smm_agent
  florist_agent trust_safety qa_agent financial_agent hr_agent orchestrator
  posta_integration
)

for s in "${SERVICES[@]}"; do
  cp "$SRC" "$ROOT/$s/Dockerfile"
  echo "created $s/Dockerfile"
done

echo "Готово: Dockerfile добавлен в ${#SERVICES[@]} сервисов."

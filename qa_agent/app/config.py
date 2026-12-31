"""Настройки QA-агента."""

APP_NAME = "QA Agent"
VERSION = "0.1.0"

# Роль в архитектуре оркестратора.
ROLE = "Escrow Gate QC"

SEVERITY_PENALTY = {"minor": 5, "major": 15, "critical": 40}

CHECKLIST_ITEMS = ["freshness", "composition", "packaging", "safety", "sla_timing", "cold_chain"]

"""Настройки агента безопасности."""

APP_NAME = "Trust, Safety & Fraud Prevention"
VERSION = "0.1.0"

# Обязательные документы для верификации.
REQUIRED_DOCS_LEGAL = ["trade_authorization", "id_document", "bank_details"]
REQUIRED_DOCS_SELF = ["trade_authorization", "id_document", "bank_details", "medical_book"]

RISK_HIGH_THRESHOLD = 40
RISK_MEDIUM_THRESHOLD = 20

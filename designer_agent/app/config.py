"""Настройки агента-дизайнера."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

APP_NAME = "Designer Agent"
VERSION = "0.1.0"

# Поддерживаемые разрешения рендеринга.
SUPPORTED_RESOLUTIONS = {"720p", "1080p", "4k", "8k"}

# Шрифт для drawtext (поддержка кириллицы). Лежит в assets/fonts/.
DRAWTEXT_FONT = str(BASE_DIR / "assets" / "fonts" / "arial.ttf")

# SMTP-нотификации (заполните реальными учётными данными).
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USE_TLS = True
SMTP_USERNAME = ""   # логин/адрес
SMTP_PASSWORD = ""   # app-password
SMTP_FROM = ""       # отправитель

# Google Drive (заполните реальными учётными данными).
GOOGLE_CREDENTIALS_FILE = ""   # путь к service-account JSON / credentials.json
GOOGLE_DRIVE_FOLDER_ID = ""    # папка для выгрузки (опционально)
GOOGLE_DRIVE_SCOPES = ["https://www.googleapis.com/auth/drive.file"]

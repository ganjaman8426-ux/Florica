"""Хранилище: Google Drive — загрузка исходников и выгрузка результатов.

Без учётных данных (GOOGLE_CREDENTIALS_FILE) работает как заглушка:
download/upload возвращают локальный путь. Для реального Drive укажите путь
к service-account JSON или OAuth2 credentials.json в config.py.
"""
import os
import re

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

from app import config


def _service():
    """Создаёт Drive-сервис. Возвращает None, если учётных данных нет."""
    creds_file = config.GOOGLE_CREDENTIALS_FILE
    if not creds_file or not os.path.exists(creds_file):
        return None
    creds = service_account.Credentials.from_service_account_file(
        creds_file, scopes=config.GOOGLE_DRIVE_SCOPES
    )
    return build("drive", "v3", credentials=creds)


def _extract_file_id(source: str) -> str:
    """Извлекает file_id из URL Google Drive, иначе возвращает source как есть."""
    m = re.search(r"/file/d/([^/?#]+)", source)
    if m:
        return m.group(1)
    m = re.search(r"[?&]id=([^&]+)", source)
    if m:
        return m.group(1)
    return source


def download(source: str) -> str:
    """Скачивает файл из Drive (source = file_id/URL) в локальный файл."""
    service = _service()
    if service is None:
        return source  # заглушка: локальный путь
    file_id = _extract_file_id(source)
    local = os.path.join(config.BASE_DIR, ".tmp", f"{file_id}.mp4")
    os.makedirs(os.path.dirname(local), exist_ok=True)
    request = service.files().get_media(fileId=file_id)
    with open(local, "wb") as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return local


def upload(local_path: str) -> str:
    """Загружает файл в Google Drive и возвращает URL просмотра."""
    service = _service()
    if service is None:
        return local_path  # заглушка: локальный путь
    meta = {"name": os.path.basename(local_path)}
    if config.GOOGLE_DRIVE_FOLDER_ID:
        meta["parents"] = [config.GOOGLE_DRIVE_FOLDER_ID]
    media = MediaFileUpload(local_path, resumable=True)
    created = service.files().create(body=meta, media_body=media, fields="id").execute()
    return f"https://drive.google.com/file/d/{created['id']}/view"

"""Тесты хранилища (Google Drive)."""
import os
from unittest.mock import MagicMock, patch

from app import storage

_TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".tmp")


def test_extract_file_id_from_url():
    assert storage._extract_file_id("https://drive.google.com/file/d/ABC123/view") == "ABC123"
    assert storage._extract_file_id("https://drive.google.com/open?id=XYZ789") == "XYZ789"


def test_extract_file_id_passthrough():
    assert storage._extract_file_id("plain_file_id") == "plain_file_id"


def test_download_fallback_without_credentials():
    # нет учётных данных -> возвращаем источник как локальный путь
    assert storage.download("s3://video.mp4") == "s3://video.mp4"


def test_upload_fallback_without_credentials():
    assert storage.upload("out.mp4") == "out.mp4"


def test_upload_uses_drive_service():
    os.makedirs(_TMP, exist_ok=True)
    path = os.path.join(_TMP, "out.mp4")
    with open(path, "wb") as fh:
        fh.write(b"fake")

    with patch("app.storage._service") as mock_svc, \
         patch("app.storage.MediaFileUpload") as mock_media:
        mock_service = MagicMock()
        mock_service.files.return_value.create.return_value.execute.return_value = {"id": "FILE123"}
        mock_svc.return_value = mock_service

        url = storage.upload(path)

        assert url == "https://drive.google.com/file/d/FILE123/view"
        mock_service.files.return_value.create.assert_called_once()

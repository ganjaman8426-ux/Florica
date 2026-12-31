"""Тесты нотификаций (SMTP) — без реальной отправки."""
from unittest.mock import MagicMock, patch

from app import notifications


def test_build_message_headers():
    msg = notifications.build_message("to@example.com", "Тема", "Тело")
    assert msg["Subject"] == "Тема"
    assert msg["To"] == "to@example.com"
    assert "Тело" in msg.get_content()


def test_send_email_calls_smtp():
    with patch("app.notifications.smtplib.SMTP") as mock_smtp:
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        assert notifications.send_email("to@example.com", "Тема", "Тело") is True
        mock_server.send_message.assert_called_once()

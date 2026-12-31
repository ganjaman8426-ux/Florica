"""Система нотификаций: email через SMTP.

Настройки SMTP лежат в config.py. Для Gmail используйте app-password
(не основной пароль) и SMTP_HOST="smtp.gmail.com", SMTP_PORT=587.
"""
import smtplib
from email.message import EmailMessage

from app import config


def build_message(to: str, subject: str, body: str) -> EmailMessage:
    """Собирает письмо (чистая функция — тестируется без SMTP)."""
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = config.SMTP_FROM or "noreply@designer.local"
    msg["To"] = to
    msg.set_content(body)
    return msg


def send_email(to: str, subject: str, body: str) -> bool:
    """Отправляет письмо через SMTP. Возвращает True при успехе."""
    msg = build_message(to, subject, body)
    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as server:
        if config.SMTP_USE_TLS:
            server.starttls()
        if config.SMTP_USERNAME:
            server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD)
        server.send_message(msg)
    return True

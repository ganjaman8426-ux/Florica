"""Скрипты интервью по ролям."""
from app import config


def script(role: str, name: str = "") -> dict:
    spec = config.ROLES.get(role)
    if spec is None:
        raise ValueError(f"unknown role: {role}")
    who = name or "кандидат"
    return {
        "role": role,
        "title": spec["title"],
        "identity_verification": config.IDENTITY_VERIFICATION_TEXT if spec["identity_verification_required"] else None,
        "greeting": f"Здравствуйте, {who}! Меня зовут FLORiCa, я HR-агент компании. Готовы ответить на несколько вопросов?",
        "questions": spec["questions"],
        "checklist": spec["checklist"],
        "closing": config.CLOSING,
    }

"""Авторские права и контент (Copyright & IP Check)."""
from app.services import common

_SOURCE_LEVELS = {
    "original": None,
    "собственный": None,
    "stock": ("low", "стоковый ассет — сохранить лицензию/чек."),
    "сток": ("low", "стоковый ассет — сохранить лицензию/чек."),
    "cc": ("low", "Creative Commons — проверить тип лицензии и атрибуцию."),
    "creative commons": ("low", "Creative Commons — проверить тип лицензии и атрибуцию."),
    "fair_use": ("medium", "цитирование — проверить объём и контекст использования."),
    "unknown": ("high", "неизвестное происхождение — риск нарушения прав."),
    "неизвестно": ("high", "неизвестное происхождение — риск нарушения прав."),
    "": ("high", "источник не указан — риск нарушения прав."),
}


def check(assets: list[dict], ai_generated: bool = False) -> dict:
    findings: list[dict] = []
    for a in assets:
        source = (a.get("source") or "").lower()
        entry = _SOURCE_LEVELS.get(source, ("high", "неизвестный тип источника."))
        if entry:
            level, explanation = entry
            findings.append(
                {
                    "fragment": a.get("name", "ассет"),
                    "risk_type": "авторские права",
                    "level": level,
                    "explanation": explanation,
                }
            )

    if ai_generated:
        findings.append(
            {
                "fragment": "ИИ-контент",
                "risk_type": "маркировка/права",
                "level": "medium",
                "explanation": "проверить маркировку ИИ-контента и права на коммерческое использование.",
            }
        )

    return {
        "verdict": common.verdict_from(findings),
        "findings": findings,
        "recommendations": common.recommendations(findings),
        "missing_data": ["подтверждения прав (лицензии/договоры/атрибуция)"],
    }

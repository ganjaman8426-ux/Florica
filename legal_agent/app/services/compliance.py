"""Соблюдение законодательства и правил платформ."""
from app.services import common

_AD_MARKERS = ["реклама", "ad", "партнёр", "спонсор", "интеграц"]
_AGE_MARKERS = ["18+", "алкогол", "табак", "казино", "ставк"]
_SPAM_MARKERS = ["http", "купи", "скидк", "распродаж", "заработ"]


def check(content: str, platform: str = "", commercial: bool = False, jurisdiction: str = "") -> dict:
    t = (content or "").lower()
    findings: list[dict] = []

    if commercial and not any(m in t for m in _AD_MARKERS):
        findings.append(
            {
                "fragment": "маркировка рекламы",
                "risk_type": "реклама",
                "level": "high",
                "explanation": "коммерческий контент без маркировки интеграции.",
            }
        )
    if any(m in t for m in _AGE_MARKERS):
        findings.append(
            {
                "fragment": "возрастное ограничение",
                "risk_type": "18+",
                "level": "high",
                "explanation": "чувствительная тема — требуется возрастное ограничение.",
            }
        )
    if any(m in t for m in _SPAM_MARKERS):
        findings.append(
            {
                "fragment": "спам/агрессивные продажи",
                "risk_type": "правила платформы",
                "level": "medium",
                "explanation": "возможные признаки спама по правилам площадок.",
            }
        )

    missing: list[str] = []
    if not platform:
        missing.append("целевая платформа")
    if not jurisdiction:
        missing.append("юрисдикция")

    return {
        "verdict": common.verdict_from(findings),
        "findings": findings,
        "recommendations": common.recommendations(findings),
        "missing_data": missing,
    }

"""Антифрод: риск-скоринг и блокировки."""
from app import config

_RULES = [
    ("anti_bypass", 40, "ANTI_BYPASS_ALERT"),
    ("price_leak", 40, "PRICE_LEAK"),
    ("suspicious_transaction", 20, "SUSPICIOUS_TX"),
    ("unverified_counterparty", 20, "UNVERIFIED"),
    ("missing_photo_before", 15, "MISSING_PHOTO_BEFORE"),
    ("missing_photo_after", 15, "MISSING_PHOTO_AFTER"),
]


def risk_assess(flags: dict) -> dict:
    score = 0
    risks: list[str] = []
    for key, weight, label in _RULES:
        if flags.get(key):
            score += weight
            risks.append(label)
    level = "high" if score >= config.RISK_HIGH_THRESHOLD else (
        "medium" if score >= config.RISK_MEDIUM_THRESHOLD else "low"
    )
    return {
        "score": min(score, 100),
        "level": level,
        "risks": risks,
        "blocked": score >= config.RISK_HIGH_THRESHOLD,
    }

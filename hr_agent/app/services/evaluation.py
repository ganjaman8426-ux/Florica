"""Оценка кандидата по чек-листу."""
from app import config


def evaluate(role: str, checklist: dict[str, bool], identity_verified: bool) -> dict:
    spec = config.ROLES.get(role)
    if spec is None:
        raise ValueError(f"unknown role: {role}")
    items = spec["checklist"]
    passed = sum(1 for item in items if checklist.get(item, False))
    score = round(passed / len(items) * 100, 1) if items else 0.0

    if spec["identity_verification_required"] and not identity_verified:
        verdict = "pending"  # обязательная верификация личности не пройдена
    elif score >= 80:
        verdict = "approved"
    elif score >= 50:
        verdict = "pending"
    else:
        verdict = "rejected"

    return {
        "score": score,
        "passed": passed,
        "total": len(items),
        "identity_verified": identity_verified,
        "verdict": verdict,
        "missing": [item for item in items if not checklist.get(item, False)],
    }

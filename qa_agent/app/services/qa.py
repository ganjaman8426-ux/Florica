"""QA-проверка: скоринг, вердикт, эскалация, эскроу-гейт."""
from app import config


def quality_score(checklist: list[dict]) -> float:
    score = 100.0
    for item in checklist:
        if not item.get("passed"):
            score -= config.SEVERITY_PENALTY.get(item.get("severity"), 5)
    return max(0.0, round(score, 1))


def verdict_from(checklist: list[dict]) -> str:
    severities = {i.get("severity") for i in checklist if not i.get("passed")}
    if "critical" in severities:
        return "rejected"
    if "major" in severities:
        return "rework"
    return "approved"


def evaluate(
    order_id: str,
    stage: str,
    checklist: list[dict],
    anti_bypass: bool = False,
    delivery_confirmed: bool = False,
) -> dict:
    score = quality_score(checklist)
    defects = [i for i in checklist if not i.get("passed")]

    verdict = verdict_from(checklist)
    escalation = None

    if anti_bypass:
        verdict = "escalated"
        escalation = "trust_safety_agent"
    elif verdict == "rejected":
        verdict = "escalated"
        if any(i.get("name") == "safety" for i in defects):
            escalation = "legal_agent"
        else:
            escalation = "human_coordinator"

    escrow_gate = (verdict == "approved") and delivery_confirmed
    content_approved = verdict == "approved"

    return {
        "order_id": order_id,
        "stage": stage,
        "verdict": verdict,
        "quality_score": score,
        "escrow_gate_passed": escrow_gate,
        "content_approved": content_approved,
        "defects": defects,
        "anti_bypass_alert": anti_bypass,
        "escalation_target": escalation,
    }

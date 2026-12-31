"""Жизненный цикл заказа: переходы, SLA-дедлайны, эскалация."""
from app import config

VALID_TRANSITIONS = {
    "NEW": {"MATCHING", "REJECTED"},
    "MATCHING": {"ACCEPTED", "REJECTED", "TIMEOUT"},
    "ACCEPTED": {"IN_PROGRESS", "REJECTED", "TIMEOUT"},
    "IN_PROGRESS": {"QC_PHOTO"},
    "QC_PHOTO": {"READY_FOR_PICKUP", "REWORK"},
    "REWORK": {"QC_PHOTO"},
    "READY_FOR_PICKUP": {"DELIVERED"},
    "DELIVERED": {"SETTLED"},
    "SETTLED": set(),
    "REJECTED": {"MATCHING"},
    "TIMEOUT": {"MATCHING"},
}


def can_transition(from_state: str, to_state: str) -> bool:
    return to_state in VALID_TRANSITIONS.get(from_state, set())


def accept_deadline_minutes(urgent: bool = False) -> int:
    return config.ACCEPT_DEADLINE_URGENT_MIN if urgent else config.ACCEPT_DEADLINE_STANDARD_MIN


def should_escalate(rejections: int, timeouts: int, available_candidates: int) -> bool:
    return rejections >= 2 or timeouts >= 2 or available_candidates <= 0

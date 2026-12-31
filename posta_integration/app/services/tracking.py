"""Трекинг отправлений: статусы и переходы."""

STATUSES = ["created", "accepted", "in_transit", "out_for_delivery", "delivered", "failed"]

TRANSITIONS = {
    "created": {"accepted", "failed"},
    "accepted": {"in_transit", "failed"},
    "in_transit": {"out_for_delivery", "failed"},
    "out_for_delivery": {"delivered", "failed"},
    "delivered": set(),
    "failed": set(),
}


def can_transition(from_status: str, to_status: str) -> bool:
    return to_status in TRANSITIONS.get(from_status, set())


def next_statuses(from_status: str) -> list[str]:
    return sorted(TRANSITIONS.get(from_status, set()))

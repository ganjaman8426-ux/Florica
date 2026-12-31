"""Оркестратор: формирование OrchestratorDecision по событию."""
from app import coordinators
from app.services import router


def decide(event: dict) -> dict:
    event_type = event.get("event_type", "")
    payload = event.get("payload", {})
    commands = router.route(event_type)
    next_state = router.NEXT_STATE.get(event_type, event_type)

    escalation = event_type in router.IMMEDIATE_ESCALATION
    reason = event_type if escalation else None
    coordinator = None

    # Отказ/таймаут флориста: эскалация при >= 2.
    if event_type in ("FLORIST_REJECTED", "FLORIST_TIMEOUT"):
        count = payload.get("rejection_count", payload.get("timeout_count", 0))
        if count >= 2:
            escalation = True
            reason = f"{event_type}_COUNT={count}"

    if escalation:
        c = coordinators.get_coordinator(coordinators.coordinator_for(event_type))
        coordinator = c["name"] if c else "Саня"

    # Эскроу-гейт: доставка + подтверждение акта/фото.
    escrow = event_type == "DELIVERED" and payload.get("confirmed_act_and_photo", False)

    return {
        "correlation_id": event.get("correlation_id", ""),
        "order_id": event.get("order_id"),
        "next_state": next_state,
        "commands": commands,
        "escrow_gate_passed": escrow,
        "escalation_required": escalation,
        "escalation_reason": reason,
        "coordinator": coordinator,
        "warnings": event.get("warnings", []),
    }

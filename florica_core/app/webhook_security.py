"""Безопасность вебхука: подпись HMAC, replay-защита, payload_hash, FSM."""
import hashlib
import hmac
import time

WEBHOOK_SECRET = "florica-webhook-secret"  # в проде — из env, с ротацией current/previous
TIMESTAMP_WINDOW_SEC = 300

# Конечный автомат статусов payment_orders.
FSM = {
    "PENDING": {"AUTHORIZED", "CAPTURED", "FAILED"},
    "AUTHORIZED": {"CAPTURED", "FAILED"},
    "CAPTURED": {"RELEASED", "REFUNDED"},
    "RELEASED": set(),
    "FAILED": set(),
    "REFUNDED": set(),
}

EVENT_TO_STATUS = {
    "payment.authorized": "AUTHORIZED",
    "payment.captured": "CAPTURED",
    "payment.failed": "FAILED",
    "payment.refunded": "REFUNDED",
    "escrow.released": "RELEASED",
}


def signature_for(timestamp: int, body: str) -> str:
    message = f"{timestamp}.{body}".encode()
    return "sha256=" + hmac.new(WEBHOOK_SECRET.encode(), message, hashlib.sha256).hexdigest()


def verify_signature(timestamp: int, body: str, signature: str, now: int | None = None) -> tuple[bool, str]:
    """Проверяет подпись и окно timestamp (±300 сек). Возвращает (ok, reason)."""
    now = now if now is not None else int(time.time())
    if abs(now - timestamp) > TIMESTAMP_WINDOW_SEC:
        return False, "stale_timestamp"
    if not hmac.compare_digest(signature_for(timestamp, body), signature):
        return False, "invalid_signature"
    return True, "ok"


def payload_hash(body: str) -> str:
    return hashlib.sha256(body.encode()).hexdigest()


def can_transition(from_status: str, event_type: str) -> bool:
    target = EVENT_TO_STATUS.get(event_type)
    return target is not None and target in FSM.get(from_status, set())

from app import webhook_security as ws


def test_signature_verify():
    ts = 1700000000
    body = '{"event_id":"e1"}'
    sig = ws.signature_for(ts, body)
    assert ws.verify_signature(ts, body, sig, now=ts)[0] is True


def test_stale_timestamp():
    ts = 1700000000
    body = "{}"
    sig = ws.signature_for(ts, body)
    ok, reason = ws.verify_signature(ts, body, sig, now=ts + 400)
    assert ok is False and reason == "stale_timestamp"


def test_invalid_signature():
    ts = 1700000000
    ok, reason = ws.verify_signature(ts, "{}", "sha256=" + "0" * 64, now=ts)
    assert ok is False and reason == "invalid_signature"


def test_payload_hash():
    assert ws.payload_hash("abc") == ws.payload_hash("abc")
    assert ws.payload_hash("abc") != ws.payload_hash("abd")


def test_fsm_transitions():
    assert ws.can_transition("PENDING", "payment.captured") is True
    assert ws.can_transition("AUTHORIZED", "payment.captured") is True
    assert ws.can_transition("CAPTURED", "escrow.released") is True
    # обратный переход запрещён
    assert ws.can_transition("CAPTURED", "payment.authorized") is False

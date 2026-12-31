from app.services import qa


def _item(name, passed, severity="minor"):
    return {"name": name, "passed": passed, "severity": severity}


def test_quality_score_all_pass():
    checklist = [_item(n, True) for n in ["freshness", "composition", "packaging", "safety", "sla_timing", "cold_chain"]]
    assert qa.quality_score(checklist) == 100.0


def test_quality_score_minor_fail():
    assert qa.quality_score([_item("packaging", False, "minor")]) == 95.0


def test_quality_score_critical_fail():
    assert qa.quality_score([_item("safety", False, "critical")]) == 60.0


def test_verdict_rework_on_major():
    assert qa.verdict_from([_item("composition", False, "major")]) == "rework"


def test_verdict_rejected_on_critical():
    assert qa.verdict_from([_item("freshness", False, "critical")]) == "rejected"


def test_evaluate_anti_bypass():
    r = qa.evaluate("o1", "qc_photo", [_item("freshness", True)], anti_bypass=True)
    assert r["verdict"] == "escalated"
    assert r["escalation_target"] == "trust_safety_agent"


def test_evaluate_critical_safety_to_legal():
    r = qa.evaluate("o1", "delivery_install", [_item("safety", False, "critical")])
    assert r["verdict"] == "escalated"
    assert r["escalation_target"] == "legal_agent"


def test_escrow_gate_requires_delivery():
    ok = [_item(n, True) for n in ["freshness", "composition", "packaging", "safety", "sla_timing", "cold_chain"]]
    assert qa.evaluate("o1", "qc_photo", ok)["escrow_gate_passed"] is False
    assert qa.evaluate("o1", "qc_photo", ok, delivery_confirmed=True)["escrow_gate_passed"] is True

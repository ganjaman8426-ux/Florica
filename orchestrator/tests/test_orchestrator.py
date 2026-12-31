from app.services import orchestrator


def test_order_created_routes_to_two_agents():
    r = orchestrator.decide({"correlation_id": "c1", "event_type": "ORDER_CREATED"})
    assert r["next_state"] == "STOCK_CHECK"
    agents = {c["target_agent"] for c in r["commands"]}
    assert agents == {"procurement_agent", "logistics_geo_agent"}


def test_delivered_escrow_gate():
    r = orchestrator.decide(
        {"correlation_id": "c1", "event_type": "DELIVERED", "payload": {"confirmed_act_and_photo": True}}
    )
    assert r["escrow_gate_passed"] is True
    assert any(c["target_agent"] == "escrow_service" for c in r["commands"])


def test_delivered_without_confirmation_blocks_escrow():
    r = orchestrator.decide({"correlation_id": "c1", "event_type": "DELIVERED", "payload": {}})
    assert r["escrow_gate_passed"] is False


def test_anti_bypass_escalates():
    r = orchestrator.decide({"correlation_id": "c1", "event_type": "ANTI_BYPASS_ALERT"})
    assert r["escalation_required"] is True


def test_florist_double_rejection_escalates():
    r = orchestrator.decide(
        {"correlation_id": "c1", "event_type": "FLORIST_REJECTED", "payload": {"rejection_count": 2}}
    )
    assert r["escalation_required"] is True


def test_content_approved_routes_to_pr_and_ui():
    r = orchestrator.decide({"correlation_id": "c1", "event_type": "CONTENT_APPROVED"})
    agents = {c["target_agent"] for c in r["commands"]}
    assert agents == {"pr_smm_agent", "ui_ux_agent"}


def test_anti_bypass_routes_to_zhora():
    r = orchestrator.decide({"correlation_id": "c1", "event_type": "ANTI_BYPASS_ALERT"})
    assert r["coordinator"] == "Жора"


def test_stock_deficit_routes_to_solomon():
    r = orchestrator.decide({"correlation_id": "c1", "event_type": "STOCK_DEFICIT"})
    assert r["coordinator"] == "Соломон"


def test_florist_rejection_routes_to_vasya():
    r = orchestrator.decide(
        {"correlation_id": "c1", "event_type": "FLORIST_REJECTED", "payload": {"rejection_count": 2}}
    )
    assert r["coordinator"] == "Вася"


def test_delivered_routes_to_financial_agent():
    r = orchestrator.decide(
        {"correlation_id": "c1", "event_type": "DELIVERED", "payload": {"confirmed_act_and_photo": True}}
    )
    assert any(c["target_agent"] == "financial_agent" for c in r["commands"])

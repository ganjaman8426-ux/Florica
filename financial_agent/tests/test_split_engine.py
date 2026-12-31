from decimal import Decimal

from app.services import financial, split_engine


def test_split_1000():
    a = split_engine.split_amounts("1000.00")
    assert a["florist"] == Decimal("380.00")
    assert a["supplier"] == Decimal("300.00")
    assert a["logistics"] == Decimal("180.00")
    assert a["platform"] == Decimal("140.00")
    assert sum(a.values()) == Decimal("1000.00")


def test_split_980_net():
    a = split_engine.split_amounts("980.00")
    assert a["florist"] == Decimal("372.40")
    assert a["supplier"] == Decimal("294.00")
    assert a["logistics"] == Decimal("176.40")
    assert a["platform"] == Decimal("137.20")


def test_split_residue_to_platform():
    a = split_engine.split_amounts("999.99")
    assert a["platform"] == Decimal("139.99")
    assert sum(a.values()) == Decimal("999.99")


def test_idempotency_key():
    assert split_engine.idempotency_key("FLR-2026-0001") == "split_FLR-2026-0001_v1"


def test_process_event():
    r = financial.process_event(
        {
            "order_id": "FLR-2026-0001",
            "gross_amount": 1000.0,
            "gateway_fee": 20.0,
            "net_amount": 980.0,
            "participants": {"florist_id": "fl_01", "supplier_id": "sup_01", "logistics_id": "log_01"},
        }
    )
    assert r["status"] == "MATCHED"
    assert r["distribution_base"] == 980.0
    assert r["splits"]["florist"]["amount"] == 372.40
    assert r["requires_human_approval"] is False


def test_split_bani_1000_mdl():
    # 1000 MDL = 100 000 бань
    a = split_engine.split_bani(100000)
    assert a["florist"] == 38000
    assert a["supplier"] == 30000
    assert a["logistics"] == 18000
    assert a["platform"] == 14000
    assert a["logistics_breakdown_bani"] == {"driver": 8000, "cold_chain": 10000}


def test_split_bani_residue_to_platform():
    # 999.99 MDL = 99 999 бань → остаток на платформу
    a = split_engine.split_bani(99999)
    parts = {k: v for k, v in a.items() if k not in ("logistics_breakdown_bani", "platform_breakdown_bani")}
    assert sum(parts.values()) == 99999


def test_split_bani_platform_breakdown():
    # 1285 MDL = 128 500 бань (пример из единого техдокумента)
    a = split_engine.split_bani(128500)
    assert a["platform"] == 17990  # 14% = 179.90 MDL
    assert a["platform_breakdown_bani"]["partner_reserve_fund"] == 3855  # 3%
    assert a["platform_breakdown_bani"]["platform_net"] == 14135  # 11% + остаток
    assert (
        a["platform_breakdown_bani"]["platform_net"] + a["platform_breakdown_bani"]["partner_reserve_fund"]
        == a["platform"]
    )

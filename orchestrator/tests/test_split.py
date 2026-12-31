import pytest
from pydantic import ValidationError

from app import schemas
from app.services import split


def test_calculate_split():
    r = split.calculate_split(1000.0)
    assert r["florist"] == 380.0
    assert r["supplier"] == 300.0
    assert r["logistics"] == 180.0
    assert r["platform"] == 140.0
    assert r["logistics_breakdown"]["driver"] == 80.0
    assert r["logistics_breakdown"]["cold_chain"] == 100.0


def test_validate_shares():
    assert split.validate_shares(0.38, 0.30, 0.18, 0.14, 0.08, 0.10) is True
    assert split.validate_shares(0.50, 0.30, 0.18, 0.14, 0.08, 0.10) is False


def test_escrow_gate():
    assert split.escrow_gate_passed(True, True) is True
    assert split.escrow_gate_passed(True, False) is False


def test_escrow_split_valid():
    s = schemas.EscrowSplit(order_total_mdl=1000.0)
    assert s.florist_ratio == 0.38


def test_escrow_split_invalid_sum():
    with pytest.raises(ValidationError):
        schemas.EscrowSplit(order_total_mdl=1000.0, florist_ratio=0.5)


def test_escrow_split_invalid_breakdown():
    with pytest.raises(ValidationError):
        schemas.EscrowSplit(order_total_mdl=1000.0, driver_ratio=0.10, cold_chain_ratio=0.10)

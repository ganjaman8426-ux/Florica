from app.services import tracking


def test_valid_transition():
    assert tracking.can_transition("created", "accepted") is True
    assert tracking.can_transition("in_transit", "out_for_delivery") is True


def test_invalid_transition():
    assert tracking.can_transition("delivered", "created") is False
    assert tracking.can_transition("created", "delivered") is False

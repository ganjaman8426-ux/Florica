from app.services import lifecycle


def test_valid_transition():
    assert lifecycle.can_transition("NEW", "MATCHING") is True
    assert lifecycle.can_transition("QC_PHOTO", "READY_FOR_PICKUP") is True


def test_invalid_transition():
    assert lifecycle.can_transition("NEW", "SETTLED") is False
    assert lifecycle.can_transition("DELIVERED", "NEW") is False


def test_accept_deadline():
    assert lifecycle.accept_deadline_minutes(False) == 15
    assert lifecycle.accept_deadline_minutes(True) == 5


def test_should_escalate():
    assert lifecycle.should_escalate(2, 0, 5) is True
    assert lifecycle.should_escalate(0, 2, 5) is True
    assert lifecycle.should_escalate(0, 0, 0) is True
    assert lifecycle.should_escalate(1, 1, 1) is False

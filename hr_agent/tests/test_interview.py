from app.services import interview


def test_florist_script():
    s = interview.script("florist", "Мария")
    assert len(s["questions"]) == 4
    assert len(s["checklist"]) == 5
    assert s["identity_verification"] is not None


def test_driver_script():
    s = interview.script("driver")
    assert len(s["questions"]) == 4
    assert s["identity_verification"] is not None


def test_welder_no_identity():
    s = interview.script("welder")
    assert s["identity_verification"] is None


def test_unknown_role():
    try:
        interview.script("nope")
    except ValueError:
        return
    raise AssertionError("unknown role should fail")

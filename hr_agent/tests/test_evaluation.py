from app.services import evaluation


def _all_true(items):
    return {item: True for item in items}


def test_approved():
    from app import config

    checklist = _all_true(config.ROLES["florist"]["checklist"])
    r = evaluation.evaluate("florist", checklist, True)
    assert r["score"] == 100.0
    assert r["verdict"] == "approved"


def test_pending_without_identity():
    from app import config

    checklist = _all_true(config.ROLES["florist"]["checklist"])
    r = evaluation.evaluate("florist", checklist, False)
    assert r["verdict"] == "pending"


def test_rejected_low_score():
    from app import config

    items = config.ROLES["florist"]["checklist"]
    checklist = {item: (i < 2) for i, item in enumerate(items)}  # 2 из 5
    r = evaluation.evaluate("florist", checklist, True)
    assert r["score"] == 40.0
    assert r["verdict"] == "rejected"

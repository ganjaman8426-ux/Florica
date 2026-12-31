from app.services import copyright as copyright_svc


def test_copyright_original():
    r = copyright_svc.check([{"name": "лого", "source": "original"}], False)
    assert r["verdict"] == "green"


def test_copyright_unknown():
    r = copyright_svc.check([{"name": "музыка", "source": "unknown"}], False)
    assert r["verdict"] == "yellow"


def test_copyright_ai():
    r = copyright_svc.check([{"name": "лого", "source": "original"}], True)
    assert r["verdict"] == "yellow"

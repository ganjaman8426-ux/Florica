from app.services import accessibility


def test_contrast_black_white():
    assert accessibility.contrast_ratio("#000000", "#FFFFFF") == 21.0


def test_contrast_symmetric():
    a = accessibility.contrast_ratio("#33332E", "#F6F1E7")
    b = accessibility.contrast_ratio("#F6F1E7", "#33332E")
    assert a == b


def test_wcag_aa_passes():
    r = accessibility.wcag_aa("#33332E", "#F6F1E7")
    assert r["passes"] is True


def test_wcag_aa_fails_same_color():
    r = accessibility.wcag_aa("#FFFFFF", "#FFFFFF")
    assert r["passes"] is False
    assert r["ratio"] == 1.0

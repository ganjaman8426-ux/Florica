from app.services import brandbook, components, tokens


def test_colors():
    names = {c["name"] for c in tokens.colors()}
    assert {"ivory", "sage", "charcoal", "gold"} <= names


def test_spacing_grid():
    assert tokens.spacing()["grid"] == 4
    assert all(s % 4 == 0 for s in tokens.spacing()["scale"])


def test_components_catalog():
    assert len(components.catalog()) >= 5


def test_screens():
    assert len(components.screens()) >= 5


def test_brandbook():
    bb = brandbook.summary()
    assert "sage" in bb["palette"]
    assert bb["carriers"]

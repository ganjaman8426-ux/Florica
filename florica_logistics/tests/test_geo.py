from app.services import geo


def test_haversine_same_point():
    assert geo.haversine_km(46.055, 28.830, 46.055, 28.830) == 0.0


def test_haversine_approx():
    d = geo.haversine_km(46.055, 28.830, 46.235, 28.830)
    assert 19.0 < d < 21.0  # ~20 км на север


def test_determine_zone_core():
    assert geo.determine_zone(46.055, 28.830) == "C_LUNGA_CORE"


def test_determine_zone_near():
    assert geo.determine_zone(46.235, 28.830) == "GAGAUZIA_NEAR"


def test_determine_zone_ext():
    assert geo.determine_zone(46.504, 28.830) == "SOUTH_MD_EXT"


def test_surcharge_core_no_fee():
    assert geo.surcharge_mdl(8.0, "C_LUNGA_CORE", 0.0) == 0.0


def test_surcharge_near_per_km():
    assert geo.surcharge_mdl(20.0, "GAGAUZIA_NEAR", 0.0) == 100.0

from app.services import adapt


def test_adapt_tiktok():
    r = adapt.adapt_tiktok("Букет к 8 Марта", "праздник")
    assert r["hook"]
    assert r["hashtags"]
    assert "9:16" in r["format"]


def test_adapt_telegram():
    r = adapt.adapt_telegram("Букет к 8 Марта", "Свежие тюльпаны")
    assert "Букет к 8 Марта" in r["caption"]
    assert r["cta"]
    assert r["links"]

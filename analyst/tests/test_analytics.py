from datetime import datetime
from types import SimpleNamespace

from app.services import analytics


def _m(views=1000, reach=900, likes=50, comments=10, shares=5, saves=5,
       clicks=20, theme="цветы", hour=12, title="Ролик"):
    return SimpleNamespace(
        views=views, reach=reach, likes=likes, comments=comments,
        shares=shares, saves=saves, clicks=clicks, theme=theme,
        content_title=title, published_at=datetime(2026, 1, 1, hour),
    )


def test_engagement_rate():
    assert analytics.engagement_rate(_m(views=1000, likes=50, comments=10, shares=5, saves=5)) == 7.0


def test_aggregate():
    agg = analytics.aggregate([_m(), _m(views=2000, likes=100)])
    assert agg["count"] == 2
    assert agg["avg_views"] == 1500.0


def test_classify():
    result = analytics.classify([_m(likes=200, title="Хит"), _m(likes=5, title="Мимо")])
    assert result["top"][0]["title"] == "Хит"
    assert result["worst"][0]["title"] == "Мимо"


def test_recommendations():
    recs = analytics.recommendations([_m(theme="цветы", likes=200), _m(theme="доставка", likes=5)])
    assert any("цветы" in r for r in recs)
    assert any(":00" in r for r in recs)

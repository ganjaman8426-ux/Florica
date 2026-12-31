from datetime import datetime

from app import models


def test_metric_crud(session, session_factory):
    session.add(models.Metric(
        platform="tiktok", content_title="Выпуск 1",
        published_at=datetime(2026, 1, 1, 12), views=1000, likes=100,
    ))
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.Metric, 1)
    assert got is not None
    assert got.views == 1000
    assert got.likes == 100
    fresh.close()

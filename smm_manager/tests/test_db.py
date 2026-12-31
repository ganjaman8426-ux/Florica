from app import models


def test_post_crud(session, session_factory):
    session.add(models.Post(platform="tiktok", title="Выпуск 1", hashtags=["#цветы"]))
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.Post, 1)
    assert got is not None
    assert got.platform == "tiktok"
    assert got.hashtags == ["#цветы"]
    fresh.close()

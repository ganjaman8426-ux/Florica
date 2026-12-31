from app import models


def test_comment_crud(session, session_factory):
    session.add(models.Comment(platform="instagram", author="Анна", text="Спасибо!", category="positive"))
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.Comment, 1)
    assert got is not None
    assert got.category == "positive"
    fresh.close()

from sqlalchemy import select

from app import models


def test_project_crud(session, session_factory):
    session.add(models.Project(name="Florica", description="Цветочный проект"))
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.Project, 1)
    assert got is not None and got.name == "Florica"
    fresh.close()


def test_content_item_create(session):
    session.add(models.Project(name="P"))
    session.commit()
    pid = session.execute(select(models.Project)).scalars().first().id
    session.add(models.ContentItem(project_id=pid, title="Выпуск 1", type="episode", script="текст"))
    session.commit()
    items = session.execute(select(models.ContentItem)).scalars().all()
    assert len(items) == 1
    assert items[0].title == "Выпуск 1"

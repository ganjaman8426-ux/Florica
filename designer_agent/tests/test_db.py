"""Тесты слоя БД (реестр задач)."""
from unittest.mock import patch

from sqlalchemy import select

from app import models
from app.db import update_task_record


def test_task_record_create_and_persist(session, session_factory):
    session.add(models.TaskRecord(task_id="task-1", status="pending"))
    session.commit()

    fresh = session_factory()  # новая сессия -> чтение реально из БД
    got = fresh.get(models.TaskRecord, "task-1")
    assert got is not None
    assert got.status == "pending"
    fresh.close()


def test_task_record_update(session):
    session.add(models.TaskRecord(task_id="task-1", status="pending"))
    session.commit()
    rec = session.get(models.TaskRecord, "task-1")
    rec.status = "done"
    rec.progress = 100.0
    rec.result_url = "https://drive.google.com/file/d/X/view"
    session.commit()

    got = session.get(models.TaskRecord, "task-1")
    assert got.status == "done"
    assert got.result_url == "https://drive.google.com/file/d/X/view"


def test_task_record_delete(session):
    session.add(models.TaskRecord(task_id="task-1"))
    session.commit()
    rec = session.get(models.TaskRecord, "task-1")
    session.delete(rec)
    session.commit()
    assert session.get(models.TaskRecord, "task-1") is None


def test_task_record_nonexistent(session):
    assert session.get(models.TaskRecord, "missing") is None


def test_task_record_list(session):
    session.add_all([models.TaskRecord(task_id="a"), models.TaskRecord(task_id="b")])
    session.commit()
    rows = session.execute(
        select(models.TaskRecord).order_by(models.TaskRecord.task_id)
    ).scalars().all()
    assert [r.task_id for r in rows] == ["a", "b"]


def test_update_task_record(session):
    session.add(models.TaskRecord(task_id="t1", status="pending"))
    session.commit()
    with patch("app.db.SessionLocal", return_value=session):
        update_task_record("t1", status="done", result_url="https://x")
    got = session.get(models.TaskRecord, "t1")
    assert got.status == "done"
    assert got.result_url == "https://x"

"""Тесты слоя БД: create / read / delete и обработка ошибок."""
import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import models


def _estimate(**kw):
    data = dict(
        request_id="est-1",
        currency="MDL",
        subtotal=86.0,
        tax=0.0,
        commission=14.0,
        total=100.0,
        split={"supplier": 30.0, "florist": 38.0, "logistics": 18.0, "drivers": 8.0, "cold_chain": 10.0, "platform": 14.0},
        lines=[{"name": "tulip", "quantity": 1, "unit_price": 86.0, "subtotal": 86.0}],
    )
    data.update(kw)
    return models.EstimateRecord(**data)


def _analyze(**kw):
    data = dict(
        request_id="ana-1",
        flower_count=5,
        width=400,
        height=400,
        dominant_colors=["#282828", "#ffffff"],
        detections=[{"bbox": [1.0, 2.0, 3.0, 4.0], "label": "bloom", "confidence": 0.9}],
    )
    data.update(kw)
    return models.AnalyzeRecord(**data)


def _generate(**kw):
    data = dict(request_id="gen-1", prompt="bouquet", image_base64="", seed=42, model="stub")
    data.update(kw)
    return models.GenerateRecord(**data)


CASES = [
    ("estimate", models.EstimateRecord, _estimate, {"total": 100.0}),
    ("analyze", models.AnalyzeRecord, _analyze, {"flower_count": 5}),
    ("generate", models.GenerateRecord, _generate, {"prompt": "bouquet"}),
]


@pytest.mark.parametrize("name,model_cls,factory,expected", CASES)
def test_create_and_persist(session, session_factory, name, model_cls, factory, expected):
    rec = factory()
    session.add(rec)
    session.commit()
    rid = rec.id

    fresh = session_factory()  # новая сессия -> чтение реально из БД
    got = fresh.get(model_cls, rid)
    assert got is not None
    for key, value in expected.items():
        assert getattr(got, key) == value
    fresh.close()


@pytest.mark.parametrize("name,model_cls,factory,expected", CASES)
def test_delete(session, session_factory, name, model_cls, factory, expected):
    rec = factory()
    session.add(rec)
    session.commit()
    rid = rec.id
    session.delete(rec)
    session.commit()

    fresh = session_factory()
    assert fresh.get(model_cls, rid) is None
    fresh.close()


@pytest.mark.parametrize(
    "model_cls", [models.AnalyzeRecord, models.GenerateRecord, models.EstimateRecord]
)
def test_get_nonexistent_returns_none(session, model_cls):
    assert session.get(model_cls, 9999) is None


@pytest.mark.parametrize("name,model_cls,factory,expected", CASES)
def test_list(session, name, model_cls, factory, expected):
    session.add_all([factory(request_id="first"), factory(request_id="second")])
    session.commit()
    rows = session.execute(select(model_cls).order_by(model_cls.id)).scalars().all()
    assert [r.request_id for r in rows] == ["first", "second"]


@pytest.mark.parametrize("name,model_cls,factory,expected", CASES)
def test_unique_request_id(session, name, model_cls, factory, expected):
    session.add_all([factory(request_id="dup"), factory(request_id="dup")])
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_estimate_json_roundtrip(session, session_factory):
    rec = _estimate()
    session.add(rec)
    session.commit()
    rid = rec.id
    fresh = session_factory()
    got = fresh.get(models.EstimateRecord, rid)
    assert got.lines == [{"name": "tulip", "quantity": 1, "unit_price": 86.0, "subtotal": 86.0}]
    assert got.split == {"supplier": 30.0, "florist": 38.0, "logistics": 18.0, "drivers": 8.0, "cold_chain": 10.0, "platform": 14.0}
    fresh.close()


def test_analyze_json_roundtrip(session, session_factory):
    rec = _analyze()
    session.add(rec)
    session.commit()
    rid = rec.id
    fresh = session_factory()
    got = fresh.get(models.AnalyzeRecord, rid)
    assert got.dominant_colors == ["#282828", "#ffffff"]
    assert got.detections == [{"bbox": [1.0, 2.0, 3.0, 4.0], "label": "bloom", "confidence": 0.9}]
    fresh.close()

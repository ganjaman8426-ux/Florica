from app import models


def test_florist_crud(session, session_factory):
    session.add(models.FloristProfile(florist_id="f1", full_name="Мария", tier="core", verified=True))
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.FloristProfile, 1)
    assert got is not None and got.tier == "core"
    fresh.close()


def test_assignment_crud(session):
    session.add(models.OrderAssignment(order_id="o1", florist_id="f1", status="NEW"))
    session.commit()
    a = session.get(models.OrderAssignment, 1)
    assert a is not None and a.status == "NEW"

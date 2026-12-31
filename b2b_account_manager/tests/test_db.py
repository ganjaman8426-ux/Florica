from app import models


def test_client_crud(session, session_factory):
    session.add(models.Client(legal_name="Отель Gloria", category="hotel", credit_limit=5000))
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.Client, 1)
    assert got is not None and got.legal_name == "Отель Gloria"
    fresh.close()


def test_order_crud(session):
    session.add(models.Client(legal_name="Клиент"))
    session.commit()
    session.add(models.Order(client_id=1, order_type="subscription", amount=1200))
    session.commit()
    o = session.get(models.Order, 1)
    assert o is not None and o.order_type == "subscription"

from app import models


def test_supplier_crud(session, session_factory):
    session.add(models.Supplier(name="FlowerBox Moldova", category="flowers", verified=True))
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.Supplier, 1)
    assert got is not None and got.verified is True
    fresh.close()


def test_quote_crud(session):
    session.add(models.Supplier(name="S"))
    session.commit()
    session.add(models.Quote(supplier_id=1, item_name="тюльпан", unit_price_mdl=17.5, moq=50))
    session.commit()
    q = session.get(models.Quote, 1)
    assert q is not None and q.unit_price_mdl == 17.5

from app import models


def test_role_create(session):
    session.add(models.Role(name="client_b2b"))
    session.commit()
    assert session.query(models.Role).filter_by(name="client_b2b").first() is not None

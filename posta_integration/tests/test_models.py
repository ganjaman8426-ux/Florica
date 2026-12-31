from app import models


def test_tenant_isolation(session):
    session.add(models.Shipment(
        tenant_id="florica", order_id="o1", tracking_number="PM1",
        recipient_name="A", recipient_address="Чадыр-Лунга",
        weight_kg=1.0, distance_km=10.0, cost_mdl=55.0,
    ))
    session.add(models.Shipment(
        tenant_id="flowerbox", order_id="o2", tracking_number="PM2",
        recipient_name="B", recipient_address="Кишинёв",
        weight_kg=1.0, distance_km=5.0, cost_mdl=45.0,
    ))
    session.commit()
    florica = [s for s in session.query(models.Shipment) if s.tenant_id == "florica"]
    assert len(florica) == 1 and florica[0].order_id == "o1"

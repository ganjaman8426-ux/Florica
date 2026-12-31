from app import models


def test_user_and_role(session, session_factory):
    role = models.Role(name="contractor")
    session.add(role)
    session.commit()
    user = models.User(
        email="m@florica.md", phone="+37360000000", password_hash="x",
        full_name="Мария", role_id=role.id,
    )
    session.add(user)
    session.commit()
    fresh = session_factory()
    got = fresh.get(models.User, user.id)
    assert got is not None and got.email == "m@florica.md"
    fresh.close()


def test_order_escrow_report(session):
    role = models.Role(name="client_b2c")
    session.add(role)
    session.commit()
    client = models.User(email="c@florica.md", phone="1", password_hash="x", full_name="C", role_id=role.id)
    session.add(client)
    session.commit()
    order = models.Order(client_id=client.id, order_type="b2c_retail", total_amount_bani=50000)
    session.add(order)
    session.commit()
    escrow = models.EscrowAccount(order_id=order.id, amount_held_bani=50000)
    session.add(escrow)
    session.commit()
    assert session.get(models.EscrowAccount, escrow.id).status == "held"


def test_split_rule_sums_to_10000_bps(session):
    rule = models.SplitRule(version=1, name="t488 core split", is_active=True)
    session.add(rule)
    session.commit()
    items = [
        ("florist", 3800, False),
        ("supplier", 3000, False),
        ("logistics_driver", 800, False),
        ("logistics_cold_chain", 1000, False),
        ("platform", 1400, True),
    ]
    for key, bps, sink in items:
        session.add(models.SplitRuleItem(split_rule_id=rule.id, participant_key=key, share_bps=bps, is_rounding_sink=sink))
    session.commit()
    rows = session.query(models.SplitRuleItem).filter_by(split_rule_id=rule.id).all()
    assert sum(i.share_bps for i in rows) == 10000
    sink = [i for i in rows if i.is_rounding_sink]
    assert len(sink) == 1 and sink[0].participant_key == "platform"

from app.services import analytics


def test_gmv():
    orders = [{"amount": 100}, {"amount": 200}, {"amount": 300}]
    assert analytics.gmv(orders) == 600.0


def test_avg_check():
    orders = [{"amount": 100}, {"amount": 200}]
    assert analytics.avg_check(orders) == 150.0


def test_order_frequency():
    orders = [{"amount": 100}] * 4
    assert analytics.order_frequency(orders, 7) == 0.57


def test_nps():
    assert analytics.nps([10, 10, 9, 8, 7]) == 60.0


def test_csat():
    assert analytics.csat([5, 4, 5]) == 93.3


def test_credit_limit():
    assert analytics.within_credit_limit(1000, 500, 400) is True
    assert analytics.within_credit_limit(1000, 500, 600) is False

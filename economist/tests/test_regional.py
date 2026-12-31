from app.services import regional


def test_budget_efficiency():
    assert regional.budget_efficiency(200000.0, 100000.0) == 2.0


def test_jobs_multiplier():
    assert regional.jobs_multiplier(10, 5) == 1.5


def test_grant_checklist():
    assert len(regional.grant_checklist()) >= 5

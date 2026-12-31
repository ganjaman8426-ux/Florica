"""Региональное бюджетирование и грантовое финансирование."""

_GRANT_CHECKLIST = [
    "финансовая модель (P&L, Cash Flow)",
    "расчёт NPV / IRR / DPP / ROI",
    "бюджетная эффективность и мультипликативный эффект",
    "смета и обоснование расходов",
    "софинансирование и источники",
    "план-график и KPI проекта",
]


def budget_efficiency(tax_revenue: float, grant_amount: float) -> float:
    """Бюджетная эффективность: налоговые поступления / грант."""
    return round(tax_revenue / grant_amount, 2) if grant_amount else 0.0


def jobs_multiplier(direct_jobs: int, indirect_jobs: int) -> float:
    """Мультипликатор занятости: (прямые + косвенные) / прямые."""
    return round((direct_jobs + indirect_jobs) / direct_jobs, 2) if direct_jobs else 0.0


def grant_checklist() -> list[str]:
    return list(_GRANT_CHECKLIST)

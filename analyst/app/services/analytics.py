"""Аналитика: ER, CTR, агрегация, классификация, рекомендации."""
from statistics import mean


def _ratio(numerator: float, denominator: float) -> float:
    return round(numerator / denominator * 100, 2) if denominator else 0.0


def engagement_rate(m) -> float:
    """Коэффициент вовлечённости ER = (лайки+комм+шеры+сохранения) / просмотры."""
    base = m.views or m.reach or 1
    interactions = (m.likes or 0) + (m.comments or 0) + (m.shares or 0) + (m.saves or 0)
    return _ratio(interactions, base)


def ctr(m) -> float:
    """CTR = клики / просмотры."""
    return _ratio(m.clicks or 0, m.views or 1)


def aggregate(metrics: list) -> dict:
    """Средние показатели: просмотры, охват, ER, CTR."""
    if not metrics:
        return {"count": 0, "avg_views": 0.0, "avg_reach": 0.0, "avg_er": 0.0, "avg_ctr": 0.0}
    n = len(metrics)
    return {
        "count": n,
        "avg_views": round(mean(m.views or 0 for m in metrics), 1),
        "avg_reach": round(mean(m.reach or 0 for m in metrics), 1),
        "avg_er": round(mean(engagement_rate(m) for m in metrics), 2),
        "avg_ctr": round(mean(ctr(m) for m in metrics), 2),
    }


def classify(metrics: list) -> dict:
    """Ранжирование: топ лучших / худших по ER."""
    if not metrics:
        return {"top": [], "worst": []}
    ranked = sorted(metrics, key=engagement_rate, reverse=True)
    top = ranked[:3]
    worst = list(reversed(ranked[-3:]))
    return {
        "top": [{"title": m.content_title, "er": engagement_rate(m)} for m in top],
        "worst": [{"title": m.content_title, "er": engagement_rate(m)} for m in worst],
    }


def recommendations(metrics: list) -> list[str]:
    """1–2 практических шага: лучшая тема и лучшее время публикации."""
    if not metrics:
        return []

    by_theme: dict = {}
    for m in metrics:
        by_theme.setdefault(m.theme or "без темы", []).append(m)
    best_theme = max(by_theme, key=lambda t: mean(engagement_rate(x) for x in by_theme[t]))

    by_hour: dict = {}
    for m in metrics:
        if m.published_at is not None:
            by_hour.setdefault(m.published_at.hour, []).append(m)
    best_hour = max(by_hour, key=lambda h: mean(engagement_rate(x) for x in by_hour[h]))

    return [
        f"Лучшая тема — «{best_theme}» (средний ER выше остальных).",
        f"Лучшее время публикации — {best_hour}:00 (по среднему ER).",
    ]

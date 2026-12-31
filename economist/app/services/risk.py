"""Управление рисками: инфляционные, валютные, регуляторные."""


def assess(inflation_rate: float, currency_risk: bool, regulatory_risk: bool) -> dict:
    risks: list[dict] = []
    hedging: list[str] = []

    if inflation_rate > 10:
        risks.append({"name": "инфляционный", "level": "high", "detail": f"инфляция {inflation_rate}%"})
        hedging.append("индексация цен в договорах, привязка к ставке")
    if currency_risk:
        risks.append({"name": "валютный", "level": "medium", "detail": "риск курсовых колебаний"})
        hedging.append("фиксация курса в договоре, хеджирование валютных позиций")
    if regulatory_risk:
        risks.append({"name": "регуляторный", "level": "medium", "detail": "изменение норм/лицензий"})
        hedging.append("мониторинг регуляторной среды, юридическое сопровождение")
    if not risks:
        risks.append({"name": "риски", "level": "low", "detail": "значимых рисков не выявлено"})

    return {"risks": risks, "hedging": hedging}

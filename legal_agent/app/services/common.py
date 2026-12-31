"""Общие помощники для отчётов."""


def verdict_from(findings: list[dict]) -> str:
    if any(f["level"] == "critical" for f in findings):
        return "red"
    return "yellow" if findings else "green"


def recommendations(findings: list[dict]) -> list[str]:
    out: list[str] = []
    for f in findings:
        if f["level"] == "critical":
            out.append(f"Критично: пересмотреть пункт «{f['fragment']}».")
        elif f["risk_type"] == "отсутствует раздел":
            out.append(f"Добавить раздел «{f['fragment']}».")
        else:
            out.append(f"Доработать «{f['fragment']}» (уровень: {f['level']}).")
    return out

"""Проверка договоров (Contract Review)."""
from app.services import common

_RISKY = [
    ("critical", "неограниченная ответственность", "unlimited liability"),
    ("high", "бессрочн", "perpetual", "эксклюзивн", "exclusive", "без возврата", "no refund"),
    ("medium", "односторонн", "unilateral", "штраф", "penalty"),
]

_REQUIRED = {
    "предмет договора": ["предмет"],
    "оплата": ["оплат", "цена", "стоимость"],
    "расторжение": ["расторжен", "termination"],
    "конфиденциальность": ["конфиденциальн", "nda", "confidential"],
    "персональные данные": ["персональн", "personal data"],
    "форс-мажор": ["форс-мажор", "force majeure"],
    "применимое право": ["применимое право", "governing law"],
}


def review(text: str, jurisdiction: str = "", role: str = "") -> dict:
    t = (text or "").lower()
    findings: list[dict] = []

    for level, *markers in _RISKY:
        for marker in markers:
            if marker in t:
                findings.append(
                    {
                        "fragment": marker,
                        "risk_type": "условие договора",
                        "level": level,
                        "explanation": f"Найдено рискованное условие: «{marker}».",
                    }
                )
                break

    for section, markers in _REQUIRED.items():
        if not any(m in t for m in markers):
            findings.append(
                {
                    "fragment": section,
                    "risk_type": "отсутствует раздел",
                    "level": "medium",
                    "explanation": f"Раздел «{section}» не найден.",
                }
            )

    missing: list[str] = []
    if not jurisdiction:
        missing.append("юрисдикция (страна/регион)")
    if not role:
        missing.append("роль стороны (исполнитель/заказчик/автор)")

    return {
        "verdict": common.verdict_from(findings),
        "findings": findings,
        "recommendations": common.recommendations(findings),
        "missing_data": missing,
    }

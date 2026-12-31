"""Комплаенс-контроль по законодательству РМ."""


def compliance_check(contract_text: str) -> dict:
    t = (contract_text or "").lower()
    checks = []
    for name, markers in [
        ("закон о внутренней торговле (231/2010)", ["231/2010", "торговл"]),
        ("защита персональных данных", ["персональн", "personal data"]),
        ("защита прав потребителей", ["потребител", "consumer"]),
    ]:
        passed = any(m in t for m in markers)
        checks.append({"name": name, "passed": passed})
    return {"passed": all(c["passed"] for c in checks), "checks": checks}

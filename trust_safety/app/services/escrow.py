"""Эскроу: автоматическая блокировка выплат при отсутствии отчётов."""


def escrow_check(photo_before: bool, photo_after: bool, qc_passed: bool, delivery_confirmed: bool) -> dict:
    reasons: list[str] = []
    if not photo_before:
        reasons.append("MISSING_PHOTO_BEFORE")
    if not photo_after:
        reasons.append("MISSING_PHOTO_AFTER")
    if not qc_passed:
        reasons.append("QC_NOT_PASSED")
    if not delivery_confirmed:
        reasons.append("DELIVERY_NOT_CONFIRMED")
    return {"allowed": not reasons, "blocked": bool(reasons), "reasons": reasons}

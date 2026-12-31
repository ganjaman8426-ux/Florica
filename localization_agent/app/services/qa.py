"""Контроль качества перевода: плейсхолдеры, длина, пропуски."""
import re

_PLACEHOLDER_RE = re.compile(r"\{[^{}]*\}|\{\{[^{}]*\}\}|%[sdw]")


def extract_placeholders(text: str) -> list[str]:
    return _PLACEHOLDER_RE.findall(text or "")


def missing_vars(source: str, target: str) -> list[str]:
    src = extract_placeholders(source)
    tgt = extract_placeholders(target)
    return [v for v in src if v not in tgt]


def check_length(text: str, max_len: int | None) -> dict:
    return {
        "text_len": len(text),
        "max_len": max_len,
        "overflow": max_len is not None and len(text) > max_len,
    }


def missing_translations(entries: dict, target_lang: str) -> list[str]:
    return [k for k, v in entries.items() if not (v.get(target_lang) or "").strip()]


def qa_report(source: str, target: str, max_len: int | None = None) -> dict:
    issues: list[dict] = []
    for v in missing_vars(source, target):
        issues.append({"type": "missing_vars", "detail": v})
    if max_len is not None and len(target) > max_len:
        issues.append({"type": "overflow", "detail": f"{len(target)} > {max_len}"})
    return {"issues": issues, "ok": not issues}

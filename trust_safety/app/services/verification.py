"""Верификация контрагентов и поставщиков."""
from app import config


def check_verification(documents: list[str], is_legal_entity: bool = False) -> dict:
    required = config.REQUIRED_DOCS_LEGAL if is_legal_entity else config.REQUIRED_DOCS_SELF
    missing = [d for d in required if d not in documents]
    return {"verified": not missing, "missing": missing, "required": required}

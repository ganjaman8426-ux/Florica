"""Дизайн-токены FlORiCa HoReCa (Minimalist Luxury)."""

COLORS = [
    {"name": "ivory", "hex": "#F6F1E7", "role": "background"},
    {"name": "sage", "hex": "#8A9B7C", "role": "accent"},
    {"name": "charcoal", "hex": "#33332E", "role": "base"},
    {"name": "gold", "hex": "#BFA76A", "role": "decorative"},
    {"name": "success", "hex": "#5B8C5A", "role": "semantic"},
    {"name": "warning", "hex": "#C2A24D", "role": "semantic"},
    {"name": "error", "hex": "#B85C5C", "role": "semantic"},
    {"name": "info", "hex": "#6B8AA0", "role": "semantic"},
]

TYPOGRAPHY = [
    {"name": "display", "font": "serif", "size": 48, "weight": 600, "usage": "бренд-блоки"},
    {"name": "h1", "font": "serif", "size": 32, "weight": 600, "usage": "заголовок страницы"},
    {"name": "h2", "font": "serif", "size": 24, "weight": 600, "usage": "заголовок раздела"},
    {"name": "body", "font": "sans-serif", "size": 16, "weight": 400, "usage": "основной текст"},
    {"name": "caption", "font": "sans-serif", "size": 12, "weight": 400, "usage": "подписи"},
]

SPACING = [4, 8, 12, 16, 24, 32, 48, 64]  # базовая сетка 4px

RADII = {"sm": 4, "md": 8, "lg": 16, "pill": 999}


def colors() -> list[dict]:
    return COLORS


def typography() -> list[dict]:
    return TYPOGRAPHY


def spacing() -> dict:
    return {"grid": 4, "scale": SPACING, "radii": RADII}

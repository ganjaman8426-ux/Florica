"""Доступность: контрастность и WCAG AA."""


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg: str, bg: str) -> float:
    """Коэффициент контрастности двух цветов (1.0–21.0)."""
    l1, l2 = _luminance(_hex_to_rgb(fg)), _luminance(_hex_to_rgb(bg))
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def wcag_aa(fg: str, bg: str, large_text: bool = False) -> dict:
    """Проверка WCAG AA: порог 4.5 (обычный текст) или 3.0 (крупный)."""
    threshold = 3.0 if large_text else 4.5
    ratio = contrast_ratio(fg, bg)
    return {
        "ratio": ratio,
        "passes": ratio >= threshold,
        "level": "AA",
        "threshold": threshold,
    }

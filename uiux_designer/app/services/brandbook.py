"""Цифровой брендбук FlORiCa HoReCa."""
from app.services import tokens


def summary() -> dict:
    return {
        "logo": "FlORiCa над HoReCa, высококонтрастный serif, вертикальные направляющие.",
        "palette": {c["name"]: c["hex"] for c in tokens.COLORS},
        "typography": "акцидентная антиква (заголовки) + нейтральный гротеск (UI).",
        "graphics": "линейные иллюстрации оливковых листьев, приглушённая золотая фольга.",
        "carriers": ["текстурированные визитки", "шёлковые ленты-бирки", "льняные каталоги с золотым тиснением"],
    }

"""Генератор видеоконтент-стратегии (сценарии, брифы, продвижение)."""
from app import config


def _hook(segment: str, composition: dict) -> str:
    name = composition.get("name") or "цветочная композиция"
    if segment == "B2B_HORECA":
        return f"До/после: как «{name}» преображает интерьер заведения"
    return f"Раскрытие бутона крупным планом: {name} за 3 секунды"


def _short_scenes(segment: str, composition: dict) -> list[dict]:
    name = composition.get("name") or "композиция"
    cta = "Заявка на абонемент HoReCa" if segment == "B2B_HORECA" else "Заказать во Florica"
    return [
        {"timecode": "0:00–0:03", "visual": "Hook: крупный план раскрытия бутона", "audio_or_vo": "ASMR шелест крафта", "on_screen_text": name},
        {"timecode": "0:03–0:20", "visual": "Процесс сборки", "audio_or_vo": "трендовая музыка (лицензия)", "on_screen_text": "сборка"},
        {"timecode": "0:20–0:35", "visual": "Результат: готовая композиция", "audio_or_vo": "мягкий акцент", "on_screen_text": "результат"},
        {"timecode": "0:35–0:45", "visual": "CTA", "audio_or_vo": "призыв к действию", "on_screen_text": cta},
    ]


def _long_scenes(segment: str, composition: dict) -> list[dict]:
    name = composition.get("name") or "композиция"
    partner = composition.get("partner_name") or "заведение"
    return [
        {"timecode": "0:00–0:30", "visual": "Тизер результата", "audio_or_vo": "интрига", "on_screen_text": name},
        {"timecode": "0:30–2:00", "visual": f"Задача клиента: {partner}", "audio_or_vo": "контекст", "on_screen_text": "задача"},
        {"timecode": "2:00–4:00", "visual": "Подбор цветов и материалов", "audio_or_vo": "экспертный комментарий", "on_screen_text": "подбор"},
        {"timecode": "4:00–7:00", "visual": "Сборка композиции", "audio_or_vo": "ASMR/музыка", "on_screen_text": "сборка"},
        {"timecode": "7:00–9:00", "visual": "Монтаж на объекте", "audio_or_vo": "процесс", "on_screen_text": "монтаж"},
        {"timecode": "9:00–12:00", "visual": "Финальный результат и кейс", "audio_or_vo": "выводы", "on_screen_text": "кейс"},
    ]


def _designer_brief(platform: str, composition: dict) -> dict:
    name = composition.get("name") or "композиция"
    return {
        "thumbnail_concept": f"Крупный план {name} на ivory-фоне, акцент sage/gold",
        "overlay_style": "тонкие линейные плашки, антиква + гротеск, без кислотных цветов",
        "safe_zone_notes": "субтитры и логотип вне нижней и правой UI-зоны (TikTok/Shorts)",
        "ui_mockup_needed": "экран заказа букета/абонемента для вставки в финал ролика",
    }


def _promotion(platform: str, segment: str, locale: str, composition: dict) -> dict:
    name = composition.get("name") or "цветочная композиция"
    hashtags = ["#florica", "#flowers", "#horeca" if segment == "B2B_HORECA" else "#bouquet"]
    if platform == "TIKTOK":
        hashtags += ["#fyp", "#florist"]
    elif platform == "YOUTUBE_SHORTS":
        hashtags += ["#shorts"]
    else:
        hashtags += ["#florist", "#casestudy"]
    cta = "Заявка на абонемент HoReCa" if segment == "B2B_HORECA" else "Заказать букет во Florica"
    title = f"{name} — {'преображение интерьера' if segment == 'B2B_HORECA' else 'свежесть в каждой детали'}"
    return {
        "title": title,
        "description": f"Как «{name}» создаётся и доставляется. Подробнее в каталоге Florica.",
        "hashtags": hashtags,
        "cta": cta,
        "pr_collab_ideas": ["локальные рестораны и отели", "микроинфлюенсеры-флористы", "ивент-агентства"],
    }


def _qa_flags(req: dict) -> list[str]:
    flags: list[str] = []
    comp = req.get("composition", {})
    if not comp.get("name"):
        flags.append("MISSING: composition.name")
    if req.get("campaign_goal") == "B2B_LEADS" and not comp.get("partner_name"):
        flags.append("MISSING: composition.partner_name для B2B-кейса")
    flags.append("REQUIRES_LEGAL_REVIEW: гарантии/SLA — только с пометкой")
    flags.append("SAFE_ZONE: субтитры/логотип вне нижней и правой UI-зоны")
    return flags


def generate(req: dict) -> dict:
    platform = req.get("platform", "TIKTOK")
    segment = req.get("segment", "B2C_RETAIL")
    composition = req.get("composition", {})
    spec = config.PLATFORMS.get(platform, config.PLATFORMS["TIKTOK"])

    scenes = _long_scenes(segment, composition) if spec["kind"] == "long" else _short_scenes(segment, composition)
    kpi = config.KPI_TARGETS.get(req.get("campaign_goal", "AWARENESS"), config.KPI_TARGETS["AWARENESS"])

    return {
        "hook": _hook(segment, composition),
        "script_scenes": scenes,
        "designer_brief": _designer_brief(platform, composition),
        "promotion": _promotion(platform, segment, req.get("locale", "ru"), composition),
        "kpi_targets": kpi,
        "qa_flags": _qa_flags(req),
    }

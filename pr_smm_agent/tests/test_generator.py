from app import config
from app.services import generator


def _req(platform="TIKTOK", segment="B2C_RETAIL", goal="AWARENESS", name="Букет тюльпанов"):
    return {
        "campaign_goal": goal,
        "platform": platform,
        "segment": segment,
        "locale": "ru",
        "composition": {"name": name, "flowers": ["тюльпан"]},
    }


def test_short_script_scenes():
    r = generator.generate(_req("TIKTOK"))
    assert r["hook"]
    assert len(r["script_scenes"]) == 4


def test_long_script_scenes():
    r = generator.generate(_req("YOUTUBE_LONG", goal="B2B_LEADS", name="Кейс оформления"))
    assert len(r["script_scenes"]) == 6


def test_platform_format():
    assert config.PLATFORMS["TIKTOK"]["format"] == "9:16"
    assert config.PLATFORMS["YOUTUBE_LONG"]["format"] == "16:9"


def test_promotion_segment_hashtag():
    r = generator.generate(_req("TIKTOK", segment="B2B_HORECA"))
    assert "#horeca" in r["promotion"]["hashtags"]


def test_qa_flags_missing_name():
    r = generator.generate({"platform": "TIKTOK", "segment": "B2C_RETAIL", "composition": {}})
    assert any("composition.name" in f for f in r["qa_flags"])

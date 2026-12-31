from app.services import metadata


def test_generate_metadata():
    result = metadata.generate(
        "Выпуск 1: Букеты к 8 Марта",
        "episode",
        "00:15 - Вступление\n00:45 - Основная часть",
        "Florica",
    )
    assert result["title_seo"].startswith("Выпуск 1")
    assert "Florica" in result["title_seo"]
    assert "episode" in result["tags"]
    assert result["timecodes"][0]["time_ms"] == 15000  # 00:15
    assert result["timecodes"][1]["label"] == "Основная часть"


def test_generate_empty_script():
    result = metadata.generate("Ролик", "reel", "", "Florica")
    assert result["description"] == ""
    assert result["timecodes"] == []

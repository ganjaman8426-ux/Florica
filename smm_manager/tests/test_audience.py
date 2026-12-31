from app.services import audience, planning


def test_reply_templates():
    assert audience.reply("price")
    assert audience.reply("negative")
    assert audience.reply("unknown") == ""


def test_negativity_guidelines():
    assert len(audience.negativity_guidelines()) >= 3


def test_recommended_slots():
    assert planning.recommended_slots("tiktok")
    assert planning.recommended_slots("unknown") == []

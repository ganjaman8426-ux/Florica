from app.services import quality


def test_quality_passed():
    result = quality.check(
        10000, "1080p",
        {"duration_ms": 10000, "resolution": "1080p", "has_logo": True, "has_captions": True},
    )
    assert result["passed"] is True


def test_quality_failed_on_duration():
    result = quality.check(
        10000, "1080p",
        {"duration_ms": 50000, "resolution": "1080p", "has_logo": True, "has_captions": True},
    )
    assert result["passed"] is False
    assert any(c["name"] == "duration" and not c["passed"] for c in result["checks"])

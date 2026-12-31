"""Тесты FFmpeg-интегратора (чистые функции, без запуска ffmpeg)."""
from app.services import design, renderer


def test_position_fixed():
    x, y = design.position_expr("top-left", None)
    assert x == "20" and y == "20"
    x, y = design.position_expr("bottom-right", None)
    assert "main_w" in x and "main_h" in y
    x, y = design.position_expr("center", None)
    assert "(main_w-overlay_w)/2" in x


def test_position_auto_uses_zone():
    zone = {"bbox": [100, 50, 200, 100]}
    x, y = design.position_expr("auto", zone)
    assert x.startswith("100+") and y.startswith("50+")


def test_build_overlay_plan():
    detections = [{"zones_of_interest": [{"bbox": [10, 20, 300, 200], "area": 5000.0}]}]
    ops = [
        {"type": "logo", "content": "florica.png", "position": "top-right", "start_ms": 0},
        {"type": "caption", "content": "Текст", "position": "auto", "start_ms": 1000, "end_ms": 5000},
    ]
    plan = design.build_overlay_plan(ops, detections)
    assert plan[0]["x"] == "main_w-overlay_w-20"
    assert plan[1]["x"].startswith("10+")  # зона интереса
    assert plan[1]["start_ms"] == 1000 and plan[1]["end_ms"] == 5000


def test_build_ffmpeg_command():
    plan = [
        {"type": "logo", "content": "florica.png", "x": "20", "y": "20", "start_ms": 0, "end_ms": None},
        {"type": "caption", "content": "Текст", "x": "20", "y": "20", "start_ms": 0, "end_ms": None},
    ]
    cmd = design.build_ffmpeg_command("in.mp4", plan, "out.mp4")
    joined = " ".join(cmd)
    assert cmd[0] == "ffmpeg"
    assert "-filter_complex" in cmd
    assert "overlay" in joined
    assert "drawtext" in joined
    assert "fontfile" in joined
    assert cmd[-1] == "out.mp4"


def test_build_overlay_plan_with_palette():
    detections = [{"zones_of_interest": []}]
    ops = [{"type": "caption", "content": "Текст", "position": "bottom-right", "start_ms": 0}]
    palette = {"palette": ["#ffffff"], "background": "#ffffff", "text_color": "#000000"}
    plan = design.build_overlay_plan(ops, detections, palette)
    assert plan[0]["color"] == "#000000"


def test_build_ffmpeg_command_with_color():
    plan = [
        {"type": "caption", "content": "Текст", "x": "20", "y": "20",
         "start_ms": 0, "end_ms": None, "color": "#000000"},
    ]
    cmd = design.build_ffmpeg_command("in.mp4", plan, "out.mp4")
    assert "fontcolor=#000000" in " ".join(cmd)


def test_build_render_command():
    cmd = renderer.build_render_command(
        "in.mp4", {"resolution": "4k", "hardware_acceleration": True}, "out.mp4"
    )
    assert "scale=3840:2160" in cmd
    assert "h264_nvenc" in cmd

    cmd = renderer.build_render_command(
        "in.mp4", {"resolution": "1080p", "hardware_acceleration": False}, "out.mp4"
    )
    assert "scale=1920:1080" in cmd
    assert "libx264" in cmd

"""Пакетный рендеринг видео через FFmpeg (разрешения до 4K/8K)."""
import subprocess

_RESOLUTIONS = {
    "720p": "1280:720",
    "1080p": "1920:1080",
    "4k": "3840:2160",
    "8k": "7680:4320",
}


def build_render_command(video_path: str, settings: dict, output_path: str) -> list[str]:
    """Собирает команду ffmpeg для рендера в нужном разрешении и кодеке."""
    scale = _RESOLUTIONS.get(settings.get("resolution", "1080p"), "1920:1080")
    codec = "h264_nvenc" if settings.get("hardware_acceleration") else "libx264"
    return [
        "ffmpeg", "-y", "-i", video_path,
        "-vf", f"scale={scale}",
        "-c:v", codec,
        "-c:a", "copy",
        output_path,
    ]


def render(video_path: str, settings: dict) -> str:
    """Рендерит видео и возвращает путь к результату."""
    resolution = settings.get("resolution", "1080p")
    out = video_path.rsplit(".", 1)[0] + f".{resolution}.mp4"
    subprocess.run(build_render_command(video_path, settings, out), check=True)
    return out

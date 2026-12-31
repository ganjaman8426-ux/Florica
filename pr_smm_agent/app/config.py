"""Настройки PR/SMM-стратега."""

APP_NAME = "PR / SMM Strategist"
VERSION = "0.1.0"

BRAND = "FlORiCa HoReCa"

PLATFORMS = {
    "TIKTOK": {"format": "9:16", "min_sec": 15, "max_sec": 45, "kind": "short"},
    "YOUTUBE_SHORTS": {"format": "9:16", "min_sec": 20, "max_sec": 60, "kind": "short"},
    "YOUTUBE_LONG": {"format": "16:9", "min_sec": 300, "max_sec": 720, "kind": "long"},
}

KPI_TARGETS = {
    "AWARENESS": {"hook_rate_3s": "≥70%", "avg_view_duration": "≥6 сек", "ctr": "≥2%", "saves_or_shares": "≥3%"},
    "B2B_LEADS": {"hook_rate_3s": "≥60%", "avg_view_duration": "≥45 сек", "ctr": "≥4%", "saves_or_shares": "≥5%"},
    "B2C_SALES": {"hook_rate_3s": "≥65%", "avg_view_duration": "≥10 сек", "ctr": "≥5%", "saves_or_shares": "≥4%"},
    "PR": {"hook_rate_3s": "≥55%", "avg_view_duration": "≥50% досмотра", "ctr": "≥1.5%", "saves_or_shares": "≥2%"},
}

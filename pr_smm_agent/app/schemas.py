"""Pydantic-модели PR/SMM-стратега."""
from typing import Optional

from pydantic import BaseModel, Field


class Composition(BaseModel):
    name: str = ""
    flowers: list[str] = Field(default_factory=list)
    style: str = ""
    occasion: Optional[str] = None
    partner_name: Optional[str] = None


class StrategyRequest(BaseModel):
    campaign_goal: str = "AWARENESS"
    platform: str = "TIKTOK"
    segment: str = "B2C_RETAIL"
    locale: str = "ru"
    composition: Composition = Field(default_factory=Composition)


class Scene(BaseModel):
    timecode: str
    visual: str
    audio_or_vo: str
    on_screen_text: str


class DesignerBrief(BaseModel):
    thumbnail_concept: str
    overlay_style: str
    safe_zone_notes: str
    ui_mockup_needed: str


class Promotion(BaseModel):
    title: str
    description: str
    hashtags: list[str]
    cta: str
    pr_collab_ideas: list[str]


class KpiTargets(BaseModel):
    hook_rate_3s: str
    avg_view_duration: str
    ctr: str
    saves_or_shares: str


class StrategyResult(BaseModel):
    hook: str
    script_scenes: list[Scene]
    designer_brief: DesignerBrief
    promotion: Promotion
    kpi_targets: KpiTargets
    qa_flags: list[str]

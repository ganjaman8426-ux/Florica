"""Pydantic-модели агента UI/UX дизайнера."""
from pydantic import BaseModel, Field


class ColorToken(BaseModel):
    name: str
    hex: str
    role: str


class TypographyToken(BaseModel):
    name: str
    font: str
    size: int
    weight: int
    usage: str


class Component(BaseModel):
    name: str
    category: str
    states: list[str]


class Screen(BaseModel):
    name: str
    scope: str


class ContrastRequest(BaseModel):
    fg: str = Field(..., description="Цвет текста, HEX.")
    bg: str = Field(..., description="Цвет фона, HEX.")
    large_text: bool = False


class ContrastResult(BaseModel):
    ratio: float
    passes: bool
    level: str
    threshold: float


class Brandbook(BaseModel):
    logo: str
    palette: dict[str, str]
    typography: str
    graphics: str
    carriers: list[str]

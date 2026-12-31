"""Pydantic-модели для валидации входных и выходных данных.

Каждый endpoint получает строго типизированный запрос и отдаёт
строго типизированный ответ — это и есть слой валидации данных.
"""
from typing import Optional

from pydantic import BaseModel, Field


# ------------------------------ /analyze ------------------------------

class AnalyzeRequest(BaseModel):
    """Запрос на анализ изображения (букета/цветов)."""
    image_base64: str = Field(
        ...,
        min_length=1,
        description="Изображение в base64 (JPEG/PNG).",
    )
    min_contour_area: int = Field(
        800, ge=1, description="Минимальная площадь контура, px²."
    )
    max_contour_area: Optional[int] = Field(
        None, ge=1, description="Максимальная площадь контура, px² (None — без ограничения)."
    )
    min_circularity: float = Field(
        0.2, ge=0.0, le=1.0, description="Минимальная округлость контура 0..1."
    )


class Detection(BaseModel):
    """Один найденный объект на изображении."""
    bbox: list[float] = Field(..., description="Рамка [x, y, width, height], px.")
    label: str = Field(..., description="Класс объекта, например 'tulip'.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Уверенность 0..1.")


class AnalyzeResult(BaseModel):
    """Результат анализа изображения."""
    flower_count: int = Field(0, description="Общее число найденных цветков.")
    detections: list[Detection] = Field(default_factory=list)
    dominant_colors: list[str] = Field(default_factory=list, description="HEX-палитра.")
    width: int = 0
    height: int = 0


class AnalyzeResponse(BaseModel):
    request_id: str
    result: AnalyzeResult


# ------------------------------ /generate ------------------------------

class GenerateRequest(BaseModel):
    """Запрос на генерацию изображения через ControlNet."""
    prompt: str = Field(..., min_length=1, description="Текстовое описание.")
    negative_prompt: str = Field("", description="Что исключить из изображения.")
    control_image_base64: Optional[str] = Field(
        None,
        description="Опорное изображение для ControlNet (контуры/глубина/поза).",
    )
    control_type: str = Field("canny", description="canny | depth | pose | scribble")
    width: int = Field(512, ge=64, le=2048)
    height: int = Field(512, ge=64, le=2048)
    num_steps: int = Field(20, ge=1, le=150)
    guidance_scale: float = Field(7.5, ge=0.0, le=30.0)
    seed: Optional[int] = Field(None, description="Для воспроизводимости.")


class GenerateResult(BaseModel):
    image_base64: str = Field("", description="Сгенерированное изображение (base64).")
    seed: Optional[int] = None
    model: str = Field("", description="Имя использованной модели.")


class GenerateResponse(BaseModel):
    request_id: str
    result: GenerateResult


# ------------------------------ /estimate ------------------------------

class EstimateItem(BaseModel):
    """Позиция сметы."""
    name: str = Field(..., description="Название, например 'tulip'.")
    quantity: float = Field(..., gt=0, description="Количество.")
    unit_price: float = Field(
        0.0,
        ge=0,
        description="Цена за единицу в валюте запроса. 0 = взять из прайс-листа.",
    )


class EstimateRequest(BaseModel):
    """Запрос на расчёт сметы."""
    items: list[EstimateItem] = Field(..., min_length=1)
    currency: str = Field(
        "MDL", min_length=3, max_length=3, description="Код валюты (ISO 4217), например MDL/EUR/USD."
    )
    tax_percent: float = Field(0.0, ge=0.0, le=100.0, description="Налог (НДС), %.")
    commission_percent: float = Field(
        14.0, ge=0.0, le=100.0, description="Доля платформы от итога (комиссия), %."
    )


class EstimateLine(BaseModel):
    name: str
    quantity: float
    unit_price: float
    subtotal: float


class CostSplit(BaseModel):
    """Распределение долей заказа."""
    supplier: float = Field(..., description="Доля поставщика (30%).")
    florist: float = Field(..., description="Доля флориста (38%).")
    logistics: float = Field(..., description="Доля логистики (18%, = drivers + cold_chain).")
    drivers: float = Field(..., description="Водители/экспедиторы (8%).")
    cold_chain: float = Field(..., description="Холодовая цепь (10%).")
    platform: float = Field(..., description="Доля платформы (14%, комиссия).")


class EstimateResult(BaseModel):
    currency: str
    lines: list[EstimateLine]
    subtotal: float
    tax: float
    commission: float
    total: float
    split: CostSplit


class EstimateResponse(BaseModel):
    request_id: str
    result: EstimateResult

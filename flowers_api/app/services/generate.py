"""Генерация изображений через ControlNet (Stable Diffusion).

Сейчас это заглушка: без установленных torch/diffusers возвращается пустое
изображение с model="". Чтобы включить реальную генерацию, установите
зависимости из requirements.txt и раскомментируйте блок _load_pipeline.
"""
from typing import Optional

from app import config


# def _load_pipeline(control_type: str):
#     """Ленивая загрузка SD + ControlNet (тяжёлые зависимости)."""
#     import torch
#     from diffusers import ControlNetModel, StableDiffusionControlNetPipeline
#
#     device = "cuda" if torch.cuda.is_available() else "cpu"
#     controlnet = ControlNetModel.from_pretrained(
#         config.CONTROLNET_MODEL_IDS[control_type], torch_dtype=torch.float16
#     )
#     pipe = StableDiffusionControlNetPipeline.from_pretrained(
#         config.SD_MODEL_ID, controlnet=controlnet, torch_dtype=torch.float16
#     ).to(device)
#     return pipe


def generate(
    prompt: str,
    negative_prompt: str = "",
    control_image_base64: Optional[str] = None,
    control_type: str = "canny",
    width: int = 512,
    height: int = 512,
    num_steps: int = 20,
    guidance_scale: float = 7.5,
    seed: Optional[int] = None,
) -> dict:
    """Возвращает словарь, совместимый с GenerateResult (заглушка)."""
    # TODO: вызвать _load_pipeline(control_type), прогнать prompt + control-изображение,
    #       декодировать результат в base64 и вернуть.
    return {
        "image_base64": "",  # base64 PNG/JPEG после включения генерации
        "seed": seed,
        "model": "",         # имя модели после включения генерации
    }

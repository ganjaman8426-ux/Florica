"""FastAPI-приложение агента UI/UX дизайнера."""
from fastapi import FastAPI

from app import schemas
from app.services import accessibility, brandbook, components, tokens

app = FastAPI(title="UI/UX Designer", version="0.1.0")


@app.get("/brandbook", response_model=schemas.Brandbook)
async def get_brandbook():
    return schemas.Brandbook(**brandbook.summary())


@app.get("/tokens/colors", response_model=list[schemas.ColorToken])
async def get_colors():
    return [schemas.ColorToken(**c) for c in tokens.colors()]


@app.get("/tokens/typography", response_model=list[schemas.TypographyToken])
async def get_typography():
    return [schemas.TypographyToken(**t) for t in tokens.typography()]


@app.get("/tokens/spacing")
async def get_spacing():
    return tokens.spacing()


@app.get("/components", response_model=list[schemas.Component])
async def get_components():
    return [schemas.Component(**c) for c in components.catalog()]


@app.get("/screens", response_model=list[schemas.Screen])
async def get_screens():
    return [schemas.Screen(**s) for s in components.screens()]


@app.post("/accessibility/contrast", response_model=schemas.ContrastResult)
async def check_contrast(req: schemas.ContrastRequest):
    return schemas.ContrastResult(**accessibility.wcag_aa(req.fg, req.bg, req.large_text))

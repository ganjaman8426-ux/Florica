"""FastAPI-приложение агента локализации."""
from fastapi import FastAPI

from app import schemas
from app.services import glossary, qa, translator

app = FastAPI(title="Localization Agent", version="0.1.0")


@app.get("/glossary")
async def get_glossary():
    return glossary.terms()


@app.post("/glossary")
async def add_glossary(term: dict):
    return {"added": glossary.add_term(term)}


@app.post("/translate", response_model=schemas.TranslateResult)
async def translate(req: schemas.TranslateRequest):
    translated = translator.translate(req.text, req.target_lang, req.source_lang)
    return schemas.TranslateResult(
        translated=translated,
        target_lang=req.target_lang,
        source_lang=req.source_lang,
        unknown_words=translator.unknown_words(req.text, req.source_lang),
    )


@app.post("/translate/dict")
async def translate_dict(req: schemas.DictRequest):
    return translator.translate_dict(req.entries, req.target_lang, req.source_lang)


@app.post("/qa", response_model=schemas.QaResult)
async def qa_report(req: schemas.QaRequest):
    return schemas.QaResult(**qa.qa_report(req.source, req.target, req.max_len))

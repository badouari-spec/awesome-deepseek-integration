"""TYEBARA — CV Enhancement router."""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..services.cv_enhancement_service import (
    analyze_cv_quality,
    enhance_cv,
    generate_cover_letter,
    optimize_for_job,
    get_templates_list,
)
from ..services.parser_service import extract_text as parse_document

router = APIRouter(prefix="/api/cv-enhance", tags=["CV Enhancement"])


class EnhanceRequest(BaseModel):
    cv_text: str
    template_key: str = "ats_pro"
    job_title: Optional[str] = None
    language: str = "fr"


class CoverLetterRequest(BaseModel):
    cv_text: str
    job_title: str
    company: str
    language: str = "fr"


class OptimizeRequest(BaseModel):
    cv_text: str
    job_description: str


@router.get("/templates")
async def list_templates():
    return get_templates_list()


@router.post("/analyze")
async def analyze_cv(file: UploadFile = File(...)):
    try:
        content = await file.read()
        text = await parse_document(content, file.filename or "")
        analysis = await analyze_cv_quality(text)
        return {"cv_text": text[:500] + "...", "analysis": analysis}
    except Exception as e:
        raise HTTPException(400, str(e))


@router.post("/analyze-text")
async def analyze_cv_text(body: dict):
    cv_text = body.get("cv_text", "")
    if not cv_text:
        raise HTTPException(400, "cv_text manquant")
    return await analyze_cv_quality(cv_text)


@router.post("/enhance")
async def enhance(req: EnhanceRequest):
    return await enhance_cv(req.cv_text, req.template_key, req.job_title, req.language)


@router.post("/enhance-file")
async def enhance_from_file(
    file: UploadFile = File(...),
    template_key: str = "ats_pro",
    job_title: Optional[str] = None,
    language: str = "fr",
):
    content = await file.read()
    text = await parse_document(content, file.filename or "")
    return await enhance_cv(text, template_key, job_title, language)


@router.post("/cover-letter")
async def cover_letter(req: CoverLetterRequest):
    letter = await generate_cover_letter(req.cv_text, req.job_title, req.company, req.language)
    return {"cover_letter": letter}


@router.post("/optimize-for-job")
async def optimize(req: OptimizeRequest):
    return await optimize_for_job(req.cv_text, req.job_description)

"""TYEBARA — Router CVs"""
import os
import shutil
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List

from ..database import get_db
from ..models.db_models import CV, Candidate
from ..models.schemas import CVResponse
from ..config import UPLOAD_DIR, MAX_FILE_MB
from ..services.parser_service import extract_text
from ..services.ai_service import parse_cv_with_llm, compute_career_score

router = APIRouter(prefix="/api/cvs", tags=["CVs"])


async def _process_cv(cv_id: str, raw_text: str, db: AsyncSession):
    """Traitement asynchrone : parse + career score via LLM."""
    result = await db.execute(select(CV).where(CV.cv_id == cv_id))
    cv = result.scalar_one_or_none()
    if not cv:
        return
    try:
        structured = await parse_cv_with_llm(raw_text)
        cv.structured = structured

        # Mise à jour candidat
        if cv.candidate_id:
            res2 = await db.execute(select(Candidate).where(Candidate.candidate_id == cv.candidate_id))
            cand = res2.scalar_one_or_none()
            if cand:
                cand.name  = structured.get("nom") or cand.name or "Candidat"
                cand.email = structured.get("email") or cand.email
                cand.phone = structured.get("telephone") or cand.phone

        await db.commit()
    except Exception as e:
        cv.structured = {"error": str(e)}
        await db.commit()


@router.post("/upload", response_model=List[CVResponse])
async def upload_cvs(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: AsyncSession = Depends(get_db),
):
    """Upload un ou plusieurs CVs (PDF, DOCX, ODT, RTF, TXT, XLSX, images...)."""
    results = []

    for file in files:
        # Validation taille
        content = await file.read()
        if len(content) > MAX_FILE_MB * 1024 * 1024:
            raise HTTPException(400, f"{file.filename}: fichier trop grand (max {MAX_FILE_MB}MB)")

        # Sauvegarde fichier
        dest = UPLOAD_DIR / file.filename
        with open(dest, "wb") as f:
            f.write(content)

        # Extraction texte
        raw_text = extract_text(file.filename, content)

        # Création candidat + CV
        import uuid
        candidate = Candidate(name="", email="")
        db.add(candidate)
        await db.flush()

        cv = CV(
            candidate_id=candidate.candidate_id,
            filename=file.filename,
            file_path=str(dest),
            raw_text=raw_text[:50000],
            structured={},
            language="fr",
        )
        db.add(cv)
        await db.flush()
        await db.commit()
        await db.refresh(cv)

        # Parsing LLM en tâche de fond
        background_tasks.add_task(_process_cv_bg, cv.cv_id, raw_text, str(db.get_bind().url))
        results.append(cv)

    return results


async def _process_cv_bg(cv_id: str, raw_text: str, db_url: str):
    """Wrapper pour le parsing en fond (nouvelle session DB)."""
    from ..database import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        await _process_cv(cv_id, raw_text, db)


@router.get("/", response_model=List[CVResponse])
async def list_cvs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CV).order_by(CV.parsed_at.desc()))
    return result.scalars().all()


@router.get("/{cv_id}", response_model=CVResponse)
async def get_cv(cv_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CV).where(CV.cv_id == cv_id))
    cv = result.scalar_one_or_none()
    if not cv:
        raise HTTPException(404, "CV introuvable")
    return cv


@router.delete("/{cv_id}")
async def delete_cv(cv_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CV).where(CV.cv_id == cv_id))
    cv = result.scalar_one_or_none()
    if not cv:
        raise HTTPException(404, "CV introuvable")
    if cv.file_path and os.path.exists(cv.file_path):
        os.remove(cv.file_path)
    await db.delete(cv)
    await db.commit()
    return {"deleted": cv_id}

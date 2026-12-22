"""TYEBARA — Router Matching"""
import asyncio
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List

from ..database import get_db
from ..models.db_models import Match, CV, Job
from ..models.schemas import MatchRequest, MatchResponse, PipelineUpdate, StatsResponse
from ..services.ai_service import score_match

router = APIRouter(prefix="/api/matching", tags=["Matching"])


async def _run_match(match_id: str, cv_structured: dict, cv_raw: str, jd_text: str):
    """Score un match en arrière-plan puis sauvegarde."""
    from ..database import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Match).where(Match.match_id == match_id))
        match = result.scalar_one_or_none()
        if not match:
            return
        try:
            scores = await score_match(cv_structured, cv_raw, jd_text)
            match.global_score            = scores["global_score"]
            match.competences_techniques  = scores["competences_techniques"]
            match.experience_pertinente   = scores["experience_pertinente"]
            match.formation               = scores["formation"]
            match.culture_fit             = scores["culture_fit"]
            match.potentiel_evolution     = scores["potentiel_evolution"]
            match.communication_leadership= scores["communication_leadership"]
            match.recommendation          = scores["recommendation"]
            match.justification           = scores["justification"]
            match.points_forts            = scores["points_forts"]
            match.points_faibles          = scores["points_faibles"]
            match.questions_entretien     = scores["questions_entretien"]
            match.plan_onboarding         = scores["plan_onboarding"]
            match.full_report             = scores.get("justifications", {})
            match.status                  = "completed"
        except Exception as e:
            match.status        = "error"
            match.error_message = str(e)
        await db.commit()


@router.post("/", response_model=List[MatchResponse])
async def create_matches(
    payload: MatchRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Lance le scoring IA pour une liste de CVs vs une fiche de poste."""
    # Récupère la fiche
    jres = await db.execute(select(Job).where(Job.job_id == payload.job_id))
    job = jres.scalar_one_or_none()
    if not job:
        raise HTTPException(404, "Fiche de poste introuvable")

    matches = []
    for cv_id in payload.cv_ids:
        cres = await db.execute(select(CV).where(CV.cv_id == cv_id))
        cv = cres.scalar_one_or_none()
        if not cv:
            continue

        # Vérifie si match existant
        existing = await db.execute(
            select(Match).where(Match.cv_id == cv_id, Match.job_id == payload.job_id)
        )
        if existing.scalar_one_or_none():
            continue

        match = Match(cv_id=cv_id, job_id=payload.job_id, status="pending")
        db.add(match)
        await db.flush()

        # Lance scoring en fond
        background_tasks.add_task(
            _run_match,
            match.match_id,
            cv.structured or {},
            cv.raw_text or "",
            job.description or "",
        )
        matches.append(match)

    await db.commit()
    for m in matches:
        await db.refresh(m)
    return matches


@router.get("/", response_model=List[MatchResponse])
async def list_matches(job_id: str = None, db: AsyncSession = Depends(get_db)):
    q = select(Match).order_by(Match.global_score.desc())
    if job_id:
        q = q.where(Match.job_id == job_id)
    result = await db.execute(q)
    matches = result.scalars().all()

    # Enrichit avec nom CV et titre job
    out = []
    for m in matches:
        d = MatchResponse.model_validate(m)
        cv_r = await db.execute(select(CV).where(CV.cv_id == m.cv_id))
        cv = cv_r.scalar_one_or_none()
        job_r = await db.execute(select(Job).where(Job.job_id == m.job_id))
        job = job_r.scalar_one_or_none()
        d.cv_name  = cv.filename if cv else ""
        d.job_title= job.title   if job else ""
        out.append(d)
    return out


@router.get("/{match_id}", response_model=MatchResponse)
async def get_match(match_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Match).where(Match.match_id == match_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "Match introuvable")
    d = MatchResponse.model_validate(m)
    cv_r = await db.execute(select(CV).where(CV.cv_id == m.cv_id))
    cv = cv_r.scalar_one_or_none()
    job_r = await db.execute(select(Job).where(Job.job_id == m.job_id))
    job = job_r.scalar_one_or_none()
    d.cv_name   = cv.filename if cv else ""
    d.job_title = job.title   if job else ""
    return d


@router.patch("/{match_id}/pipeline", response_model=MatchResponse)
async def update_pipeline(match_id: str, payload: PipelineUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Match).where(Match.match_id == match_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "Match introuvable")
    m.pipeline_status = payload.pipeline_status
    if payload.notes is not None:
        m.notes = payload.notes
    await db.commit()
    await db.refresh(m)
    return m


@router.delete("/{match_id}")
async def delete_match(match_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Match).where(Match.match_id == match_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "Match introuvable")
    await db.delete(m)
    await db.commit()
    return {"deleted": match_id}


@router.get("/stats/overview", response_model=StatsResponse)
async def stats_overview(db: AsyncSession = Depends(get_db)):
    nb_cvs    = (await db.execute(select(func.count(CV.cv_id)))).scalar() or 0
    nb_jobs   = (await db.execute(select(func.count(Job.job_id)))).scalar() or 0
    nb_matches= (await db.execute(select(func.count(Match.match_id)))).scalar() or 0
    nb_top    = (await db.execute(
        select(func.count(Match.match_id)).where(Match.recommendation == "TOP_MATCH")
    )).scalar() or 0
    nb_pending= (await db.execute(
        select(func.count(Match.match_id)).where(Match.status == "pending")
    )).scalar() or 0

    # Pipeline distribution
    pipeline_rows = await db.execute(
        select(Match.pipeline_status, func.count(Match.match_id))
        .group_by(Match.pipeline_status)
    )
    pipeline = {r[0]: r[1] for r in pipeline_rows.all() if r[0]}

    # Score distribution
    matches_all = (await db.execute(select(Match.global_score))).scalars().all()
    dist = {"excellent": 0, "bon": 0, "moyen": 0, "faible": 0}
    for s in matches_all:
        if s is None:
            continue
        if s >= 80:   dist["excellent"] += 1
        elif s >= 60: dist["bon"] += 1
        elif s >= 40: dist["moyen"] += 1
        else:         dist["faible"] += 1

    # Derniers matchs
    recent_q = await db.execute(
        select(Match).where(Match.status == "completed")
        .order_by(Match.created_at.desc()).limit(5)
    )
    recent = []
    for m in recent_q.scalars():
        cv_r = await db.execute(select(CV).where(CV.cv_id == m.cv_id))
        cv   = cv_r.scalar_one_or_none()
        job_r= await db.execute(select(Job).where(Job.job_id == m.job_id))
        job  = job_r.scalar_one_or_none()
        recent.append({
            "match_id":     m.match_id,
            "cv_name":      cv.filename if cv else "",
            "job_title":    job.title   if job else "",
            "global_score": m.global_score,
            "recommendation": m.recommendation,
            "pipeline_status": m.pipeline_status,
        })

    return StatsResponse(
        nb_cvs=nb_cvs, nb_jobs=nb_jobs, nb_matches=nb_matches,
        nb_top=nb_top, nb_pending=nb_pending,
        pipeline=pipeline, score_distribution=dist,
        recent_matches=recent, top_skills=[],
    )

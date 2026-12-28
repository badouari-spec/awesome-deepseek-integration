"""TYEBARA — Router Demandeurs d'Emploi (profils enrichis)"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from ..database import get_db
from ..models.db_models import DemandeurEmploi
from ..services.ai_service import score_employabilite

router = APIRouter(prefix="/api/demandeurs", tags=["demandeurs"])


@router.get("")
async def list_demandeurs(
    q: Optional[str] = None,
    statut: Optional[str] = None,
    situation_sociale: Optional[str] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(DemandeurEmploi)
    if q:
        stmt = stmt.where(
            DemandeurEmploi.nom.ilike(f"%{q}%") |
            DemandeurEmploi.metier_cible.ilike(f"%{q}%")
        )
    if statut:
        stmt = stmt.where(DemandeurEmploi.statut == statut)
    if situation_sociale:
        stmt = stmt.where(DemandeurEmploi.situation_sociale == situation_sociale)
    stmt = stmt.limit(limit).order_by(DemandeurEmploi.created_at.desc())
    result = await db.execute(stmt)
    return [d.__dict__ for d in result.scalars().all()]


@router.post("")
async def create_demandeur(data: dict, db: AsyncSession = Depends(get_db)):
    d = DemandeurEmploi(**{k: v for k, v in data.items() if hasattr(DemandeurEmploi, k)})
    db.add(d)
    await db.commit()
    await db.refresh(d)
    return d


@router.get("/{demandeur_id}")
async def get_demandeur(demandeur_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DemandeurEmploi).where(DemandeurEmploi.demandeur_id == demandeur_id)
    )
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Demandeur introuvable")
    return d


@router.put("/{demandeur_id}")
async def update_demandeur(demandeur_id: str, data: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DemandeurEmploi).where(DemandeurEmploi.demandeur_id == demandeur_id)
    )
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Demandeur introuvable")
    for k, v in data.items():
        if hasattr(d, k) and k != "demandeur_id":
            setattr(d, k, v)
    await db.commit()
    await db.refresh(d)
    return d


@router.delete("/{demandeur_id}")
async def delete_demandeur(demandeur_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DemandeurEmploi).where(DemandeurEmploi.demandeur_id == demandeur_id)
    )
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Demandeur introuvable")
    await db.delete(d)
    await db.commit()
    return {"deleted": True}


@router.post("/{demandeur_id}/score-employabilite")
async def calculer_score(demandeur_id: str, db: AsyncSession = Depends(get_db)):
    """Lance le calcul IA du score d'employabilité du demandeur."""
    result = await db.execute(
        select(DemandeurEmploi).where(DemandeurEmploi.demandeur_id == demandeur_id)
    )
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Demandeur introuvable")
    score = await score_employabilite(d)
    d.score_employabilite = score
    await db.commit()
    return {"score_employabilite": score, "demandeur_id": demandeur_id}

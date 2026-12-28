"""TYEBARA — Router Entreprises (CRM Employeurs)"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from ..database import get_db
from ..models.db_models import Entreprise, Job

router = APIRouter(prefix="/api/entreprises", tags=["entreprises"])


@router.get("")
async def list_entreprises(
    q: Optional[str] = Query(None),
    type_org: Optional[str] = None,
    secteur: Optional[str] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Entreprise)
    if q:
        stmt = stmt.where(Entreprise.nom.ilike(f"%{q}%"))
    if type_org:
        stmt = stmt.where(Entreprise.type_org == type_org)
    if secteur:
        stmt = stmt.where(Entreprise.secteur.ilike(f"%{secteur}%"))
    stmt = stmt.limit(limit).order_by(Entreprise.nom)
    result = await db.execute(stmt)
    entreprises = result.scalars().all()
    out = []
    for e in entreprises:
        nb_offres = await db.execute(
            select(func.count()).where(Job.entreprise_id == e.entreprise_id, Job.status == "active")
        )
        out.append({**e.__dict__, "nb_offres_actives": nb_offres.scalar()})
    return out


@router.post("")
async def create_entreprise(data: dict, db: AsyncSession = Depends(get_db)):
    e = Entreprise(**{k: v for k, v in data.items() if hasattr(Entreprise, k)})
    db.add(e)
    await db.commit()
    await db.refresh(e)
    return e


@router.get("/{entreprise_id}")
async def get_entreprise(entreprise_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Entreprise).where(Entreprise.entreprise_id == entreprise_id))
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Entreprise introuvable")
    offres = await db.execute(select(Job).where(Job.entreprise_id == entreprise_id))
    return {**e.__dict__, "offres": [o.__dict__ for o in offres.scalars().all()]}


@router.put("/{entreprise_id}")
async def update_entreprise(entreprise_id: str, data: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Entreprise).where(Entreprise.entreprise_id == entreprise_id))
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Entreprise introuvable")
    for k, v in data.items():
        if hasattr(e, k) and k != "entreprise_id":
            setattr(e, k, v)
    await db.commit()
    await db.refresh(e)
    return e


@router.delete("/{entreprise_id}")
async def delete_entreprise(entreprise_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Entreprise).where(Entreprise.entreprise_id == entreprise_id))
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Entreprise introuvable")
    await db.delete(e)
    await db.commit()
    return {"deleted": True}

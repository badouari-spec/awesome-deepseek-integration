"""TYEBARA — Router Organisations Internationales & Programmes d'Insertion"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from ..database import get_db
from ..models.db_models import (
    OrganisationInternationale, ProgrammeInsertion,
    CandidatureProgramme, DemandeurEmploi
)

router = APIRouter(prefix="/api/organisations", tags=["organisations"])


# ── Organisations ────────────────────────────────────────────────

@router.get("")
async def list_organisations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(OrganisationInternationale).order_by(OrganisationInternationale.sigle))
    orgs = result.scalars().all()
    out = []
    for o in orgs:
        progs = await db.execute(
            select(ProgrammeInsertion).where(ProgrammeInsertion.org_id == o.org_id)
        )
        out.append({**o.__dict__, "nb_programmes": len(progs.scalars().all())})
    return out


@router.post("")
async def create_organisation(data: dict, db: AsyncSession = Depends(get_db)):
    o = OrganisationInternationale(**{k: v for k, v in data.items()
                                      if hasattr(OrganisationInternationale, k)})
    db.add(o)
    await db.commit()
    await db.refresh(o)
    return o


@router.get("/{org_id}")
async def get_organisation(org_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(OrganisationInternationale).where(OrganisationInternationale.org_id == org_id)
    )
    o = result.scalar_one_or_none()
    if not o:
        raise HTTPException(404, "Organisation introuvable")
    progs = await db.execute(
        select(ProgrammeInsertion).where(ProgrammeInsertion.org_id == org_id)
    )
    return {**o.__dict__, "programmes": [p.__dict__ for p in progs.scalars().all()]}


# ── Programmes ───────────────────────────────────────────────────

@router.get("/programmes/all")
async def list_programmes(
    statut: Optional[str] = None,
    cible: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ProgrammeInsertion)
    if statut:
        stmt = stmt.where(ProgrammeInsertion.statut == statut)
    result = await db.execute(stmt)
    programmes = result.scalars().all()
    if cible:
        programmes = [p for p in programmes if cible in (p.cible or [])]
    return programmes


@router.post("/{org_id}/programmes")
async def create_programme(org_id: str, data: dict, db: AsyncSession = Depends(get_db)):
    p = ProgrammeInsertion(org_id=org_id, **{k: v for k, v in data.items()
                                              if hasattr(ProgrammeInsertion, k) and k != "org_id"})
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return p


@router.get("/programmes/{programme_id}")
async def get_programme(programme_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ProgrammeInsertion).where(ProgrammeInsertion.programme_id == programme_id)
    )
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Programme introuvable")
    # Récupérer les candidatures
    cands = await db.execute(
        select(CandidatureProgramme).where(CandidatureProgramme.programme_id == programme_id)
    )
    return {**p.__dict__, "candidatures": [c.__dict__ for c in cands.scalars().all()]}


@router.post("/programmes/{programme_id}/candidatures")
async def soumettre_candidature(programme_id: str, data: dict, db: AsyncSession = Depends(get_db)):
    """Soumettre un demandeur à un programme d'insertion."""
    c = CandidatureProgramme(
        programme_id=programme_id,
        demandeur_id=data["demandeur_id"],
        notes_suivi=data.get("notes_suivi", ""),
        conseiller=data.get("conseiller", ""),
    )
    db.add(c)
    await db.commit()
    await db.refresh(c)
    return c


@router.put("/programmes/{programme_id}/candidatures/{cand_id}")
async def update_candidature(programme_id: str, cand_id: str, data: dict,
                              db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CandidatureProgramme).where(CandidatureProgramme.cand_id == cand_id)
    )
    c = result.scalar_one_or_none()
    if not c:
        raise HTTPException(404, "Candidature introuvable")
    for k, v in data.items():
        if hasattr(c, k) and k not in ("cand_id", "programme_id"):
            setattr(c, k, v)
    await db.commit()
    await db.refresh(c)
    return c

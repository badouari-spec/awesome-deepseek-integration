"""TYEBARA — Router Apprentissage & Auto-amélioration"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from ..services.learning_service import (
    record_feedback,
    get_learning_stats,
    load_custom_instructions,
    save_custom_instructions,
)

router = APIRouter(prefix="/api/learning", tags=["Apprentissage IA"])


class FeedbackRequest(BaseModel):
    match_id: int
    rating: int          # 1-5 étoiles
    comment: Optional[str] = ""


class CustomInstructions(BaseModel):
    secteur: Optional[str] = ""
    valeurs_entreprise: Optional[str] = ""
    criteres_prioritaires: Optional[str] = ""
    criteres_eliminatoires: Optional[str] = ""
    style_management: Optional[str] = ""
    contexte_marche: Optional[str] = ""
    instructions_libres: Optional[str] = ""


@router.post("/feedback")
async def submit_feedback(req: FeedbackRequest):
    """Le recruteur note un match — TYEBARA apprend."""
    if not 1 <= req.rating <= 5:
        raise HTTPException(400, "Rating doit être entre 1 et 5")
    ok = await record_feedback(req.match_id, req.rating, req.comment)
    if not ok:
        raise HTTPException(404, "Match non trouvé")
    return {
        "message": "Merci ! TYEBARA a enregistré votre feedback et va s'améliorer.",
        "match_id": req.match_id,
        "rating": req.rating,
    }


@router.get("/stats")
async def learning_stats():
    """Statistiques d'apprentissage de TYEBARA."""
    return await get_learning_stats()


@router.get("/instructions")
async def get_instructions():
    """Instructions personnalisées de l'agence."""
    return load_custom_instructions()


@router.post("/instructions")
async def update_instructions(data: CustomInstructions):
    """Met à jour les instructions personnalisées — appliquées immédiatement."""
    save_custom_instructions(data.dict())
    return {
        "message": "Instructions mises à jour. TYEBARA les applique dès le prochain matching.",
        "data": data.dict(),
    }

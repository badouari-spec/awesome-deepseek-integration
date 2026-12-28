"""TYEBARA — Router Ollama: installation, modèles, configuration"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json
from ..services.ollama_service import (
    check_ollama_status, list_local_models, pull_model_stream,
    get_install_guide, delete_model, OLLAMA_MODELS_RECOMMANDES
)

router = APIRouter(prefix="/api/ollama", tags=["ollama"])

class PullModelRequest(BaseModel):
    model_name: str

class DeleteModelRequest(BaseModel):
    model_name: str

@router.get("/status")
async def ollama_status():
    """Vérifie si Ollama est installé et en cours d'exécution"""
    return await check_ollama_status()

@router.get("/models")
async def liste_modeles_locaux():
    """Liste les modèles Ollama installés localement"""
    return {
        "installed": await list_local_models(),
        "recommandes": OLLAMA_MODELS_RECOMMANDES
    }

@router.get("/install-guide")
async def guide_installation():
    """Guide d'installation Ollama selon la plateforme"""
    return await get_install_guide()

@router.post("/pull")
async def telecharger_modele(req: PullModelRequest):
    """Télécharge un modèle Ollama (streaming progress)"""
    async def stream_pull():
        async for chunk in pull_model_stream(req.model_name):
            yield json.dumps(chunk) + "\n"

    return StreamingResponse(stream_pull(), media_type="application/x-ndjson")

@router.delete("/models/{model_name}")
async def supprimer_modele(model_name: str):
    """Supprime un modèle Ollama local"""
    return await delete_model(model_name)

@router.get("/recommended")
async def modeles_recommandes():
    """Liste des modèles recommandés pour TYEBARA"""
    return {
        "models": OLLAMA_MODELS_RECOMMANDES,
        "conseil_debutant": {
            "modele": "llama3.2",
            "raison": "Meilleur rapport qualité/taille pour débuter",
            "commande": "ollama pull llama3.2",
            "ram_requise": "8 GB minimum"
        }
    }

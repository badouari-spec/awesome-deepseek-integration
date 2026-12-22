"""TYEBARA — Router Paramètres & LLM"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import httpx

from ..config import (
    LLM_PROVIDER, LLM_MODEL, OLLAMA_URL,
    APP_NAME, APP_VERSION, PROVIDER_MODELS
)
from ..services.ai_service import list_ollama_models

router = APIRouter(prefix="/api/settings", tags=["Paramètres"])


class LLMSettings(BaseModel):
    provider: str
    model: str
    ollama_url: Optional[str] = None


@router.get("/")
async def get_settings():
    ollama_models = await list_ollama_models()
    return {
        "app_name":     APP_NAME,
        "app_version":  APP_VERSION,
        "llm_provider": LLM_PROVIDER,
        "llm_model":    LLM_MODEL,
        "ollama_url":   OLLAMA_URL,
        "ollama_models":ollama_models,
        "provider_models": PROVIDER_MODELS,
    }


@router.get("/llm/models")
async def get_ollama_models():
    models = await list_ollama_models()
    return {"models": models, "current": LLM_MODEL, "provider": LLM_PROVIDER}


@router.get("/health")
async def health_check():
    """Vérifie la connectivité Ollama."""
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get(f"{OLLAMA_URL}/api/tags")
            models = [m["name"] for m in r.json().get("models", [])]
            return {"ollama": "ok", "models": models, "count": len(models)}
    except Exception as e:
        return {"ollama": "offline", "error": str(e), "models": []}

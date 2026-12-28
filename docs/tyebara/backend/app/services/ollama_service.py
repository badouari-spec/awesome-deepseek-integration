"""TYEBARA — Service Ollama: installation, gestion, téléchargement modèles"""
import httpx
import asyncio
import json
import platform
from typing import Optional

OLLAMA_BASE_URL = "http://localhost:11434"

OLLAMA_MODELS_RECOMMANDES = [
    {
        "id": "llama3.2:3b",
        "nom": "LLaMA 3.2 3B",
        "taille_gb": 2.0,
        "usage": "Matching CV léger, chat basique",
        "vitesse": "Très rapide",
        "ram_mini_gb": 4,
        "recommande_pour": "PC standard (8GB RAM)",
        "gratuit": True
    },
    {
        "id": "llama3.2:latest",
        "nom": "LLaMA 3.2 (défaut)",
        "taille_gb": 2.0,
        "usage": "Usage général TYEBARA",
        "vitesse": "Rapide",
        "ram_mini_gb": 4,
        "recommande_pour": "Usage quotidien",
        "gratuit": True
    },
    {
        "id": "mistral:7b",
        "nom": "Mistral 7B",
        "taille_gb": 4.1,
        "usage": "Matching avancé, amélioration CV",
        "vitesse": "Modéré",
        "ram_mini_gb": 8,
        "recommande_pour": "PC puissant (16GB RAM)",
        "gratuit": True
    },
    {
        "id": "qwen2.5:7b",
        "nom": "Qwen 2.5 7B (Multilingue)",
        "taille_gb": 4.7,
        "usage": "Excellent français + langues africaines",
        "vitesse": "Modéré",
        "ram_mini_gb": 8,
        "recommande_pour": "Conseillé pour CI",
        "gratuit": True
    },
    {
        "id": "deepseek-r1:7b",
        "nom": "DeepSeek R1 7B",
        "taille_gb": 4.7,
        "usage": "Analyse RH approfondie",
        "vitesse": "Modéré",
        "ram_mini_gb": 8,
        "recommande_pour": "Analyses complexes",
        "gratuit": True
    },
    {
        "id": "phi3:mini",
        "nom": "Phi-3 Mini (Microsoft)",
        "taille_gb": 2.3,
        "usage": "Rapide, qualité surprenante",
        "vitesse": "Très rapide",
        "ram_mini_gb": 4,
        "recommande_pour": "Machines limitées",
        "gratuit": True
    }
]

OLLAMA_INSTALL_GUIDE = {
    "windows": {
        "url_download": "https://ollama.com/download/windows",
        "etapes": [
            "1. Télécharger OllamaSetup.exe depuis ollama.com",
            "2. Exécuter OllamaSetup.exe (admin recommandé)",
            "3. Ollama démarre automatiquement dans la barre des tâches",
            "4. Vérifier: ouvrir CMD → taper 'ollama --version'",
            "5. Télécharger un modèle: 'ollama pull llama3.2'"
        ],
        "commandes": [
            "ollama --version",
            "ollama pull llama3.2",
            "ollama list",
            "ollama serve"
        ]
    },
    "macos": {
        "url_download": "https://ollama.com/download/mac",
        "etapes": [
            "1. Télécharger Ollama.dmg",
            "2. Glisser dans Applications",
            "3. Lancer Ollama depuis les Applications",
            "4. Terminal: ollama pull llama3.2"
        ]
    },
    "linux": {
        "commande_install": "curl -fsSL https://ollama.com/install.sh | sh",
        "etapes": [
            "1. curl -fsSL https://ollama.com/install.sh | sh",
            "2. ollama serve &",
            "3. ollama pull llama3.2"
        ]
    }
}

async def check_ollama_status() -> dict:
    """Vérifie si Ollama est installé et fonctionnel"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if r.status_code == 200:
                models = r.json().get("models", [])
                return {
                    "status": "running",
                    "url": OLLAMA_BASE_URL,
                    "models_installed": [m["name"] for m in models],
                    "models_count": len(models),
                    "message": f"✅ Ollama actif — {len(models)} modèle(s) installé(s)"
                }
    except Exception:
        pass
    return {
        "status": "not_running",
        "url": OLLAMA_BASE_URL,
        "models_installed": [],
        "models_count": 0,
        "message": "❌ Ollama non détecté sur localhost:11434"
    }

async def list_local_models() -> list:
    """Liste les modèles Ollama installés localement"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if r.status_code == 200:
                models = r.json().get("models", [])
                return [{
                    "name": m["name"],
                    "size_gb": round(m.get("size", 0) / 1e9, 1),
                    "modified": m.get("modified_at", ""),
                    "digest": m.get("digest", "")[:12]
                } for m in models]
    except Exception:
        pass
    return []

async def pull_model_stream(model_name: str):
    """Télécharge un modèle Ollama (stream progress)"""
    async with httpx.AsyncClient(timeout=300.0) as client:
        async with client.stream("POST", f"{OLLAMA_BASE_URL}/api/pull",
                                  json={"name": model_name}) as r:
            async for line in r.aiter_lines():
                if line:
                    try:
                        yield json.loads(line)
                    except Exception:
                        pass

async def get_install_guide() -> dict:
    """Retourne le guide d'installation selon la plateforme"""
    system = platform.system().lower()
    if "windows" in system:
        plat = "windows"
    elif "darwin" in system:
        plat = "macos"
    else:
        plat = "linux"
    return {
        "platform": plat,
        "guide": OLLAMA_INSTALL_GUIDE.get(plat, OLLAMA_INSTALL_GUIDE["linux"]),
        "models_recommandes": OLLAMA_MODELS_RECOMMANDES,
        "conseil": "Commencez par 'llama3.2' (2GB) si votre PC a 8GB RAM ou moins"
    }

async def delete_model(model_name: str) -> dict:
    """Supprime un modèle local"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.delete(f"{OLLAMA_BASE_URL}/api/delete",
                                    json={"name": model_name})
            if r.status_code == 200:
                return {"success": True, "message": f"Modèle {model_name} supprimé"}
    except Exception as e:
        return {"success": False, "message": str(e)}
    return {"success": False, "message": "Erreur suppression"}

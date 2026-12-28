"""TYEBARA — Agent IA router (Claude meta-agent pour créer des fonctionnalités)."""
import json
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from ..services.ai_service import llm_complete

router = APIRouter(prefix="/api/agent", tags=["Agent IA"])

TYEBARA_CONTEXT = """Tu es l'Agent IA TYEBARA, un assistant expert en développement RH et en recrutement.
Tu fais partie du logiciel TYEBARA — une plateforme d'intelligence talent pour l'Afrique.
Tu travailles pour Agence Emploi Jeunes / Agence Prestige, Abidjan, Côte d'Ivoire.

Tes capacités:
1. Créer de nouvelles fonctionnalités pour TYEBARA (analyse des besoins, spécifications, code)
2. Analyser des CVs et profils de candidats
3. Rédiger des offres d'emploi optimisées
4. Conseiller sur les pratiques RH pour l'Afrique de l'Ouest
5. Générer des programmes d'insertion adaptés aux populations vulnérables
6. Produire des rapports d'analyse recrutement
7. Proposer des améliorations du logiciel

Le stack technique de TYEBARA:
- Frontend: HTML/CSS/JS vanilla (SPA)
- Backend: FastAPI Python
- Base de données: SQLite avec SQLAlchemy async
- IA: Claude API (Anthropic) + Ollama local
- Intégration: Google Drive pour les données

Quand on te demande de créer une fonctionnalité:
1. Analyse le besoin
2. Fournis les spécifications détaillées
3. Génère le code (HTML/CSS/JS pour le frontend, Python pour le backend)
4. Donne les instructions d'intégration

Réponds toujours en français, avec professionnalisme et expertise métier."""


class Message(BaseModel):
    role: str
    content: str


class AgentRequest(BaseModel):
    messages: List[Message]
    context: Optional[str] = None
    mode: str = "general"


class FeatureRequest(BaseModel):
    description: str
    module: str = "frontend"
    priority: str = "medium"


@router.post("/chat")
async def agent_chat(req: AgentRequest):
    system = TYEBARA_CONTEXT
    if req.context:
        system += f"\n\nContexte supplémentaire:\n{req.context}"
    if req.mode == "cv":
        system += "\n\nTu es en mode analyse CV. Concentre-toi sur l'évaluation et l'amélioration des profils candidats."
    elif req.mode == "feature":
        system += "\n\nTu es en mode création de fonctionnalité. Génère du code production-ready pour TYEBARA."
    elif req.mode == "hr":
        system += "\n\nTu es en mode conseil RH. Fournis des conseils experts adaptés au marché ivoirien et africain."

    messages = [{"role": m.role, "content": m.content} for m in req.messages]
    messages_with_sys = [{"role": "system", "content": system}] + messages
    result = await llm_complete(messages_with_sys, temperature=0.4, max_tokens=4096)
    return {"response": result, "mode": req.mode}


@router.post("/create-feature")
async def create_feature(req: FeatureRequest):
    prompt = f"""Crée une nouvelle fonctionnalité pour TYEBARA:

Description: {req.description}
Module: {req.module}
Priorité: {req.priority}

Fournis:
1. **Analyse du besoin** (2-3 phrases)
2. **Spécifications techniques** (liste des composants à créer/modifier)
3. **Code complet** pour le module {req.module}:
   - Si frontend: HTML + CSS + JavaScript
   - Si backend: Python FastAPI (router + service)
4. **Instructions d'intégration** (où et comment ajouter ce code dans TYEBARA)
5. **Tests recommandés**

Format ton code dans des blocs markdown avec le langage approprié."""
    messages = [
        {"role": "system", "content": TYEBARA_CONTEXT},
        {"role": "user", "content": prompt},
    ]
    result = await llm_complete(messages, temperature=0.3, max_tokens=8000)
    return {"feature": result, "description": req.description, "module": req.module}


@router.post("/generate-job-post")
async def generate_job_post(body: dict):
    title = body.get("title", "")
    company = body.get("company", "")
    sector = body.get("sector", "")
    requirements = body.get("requirements", "")
    prompt = f"""Rédige une offre d'emploi professionnelle et attractive pour le marché ivoirien/africain:

Poste: {title}
Entreprise: {company}
Secteur: {sector}
Exigences: {requirements}

L'offre doit:
- Être moderne et inclusive
- Mettre en valeur les avantages
- Inclure des critères clairs
- Respecter les standards du marché local
- Format: Mission, Responsabilités, Profil requis, Avantages, Candidature"""
    messages = [{"role": "user", "content": prompt}]
    result = await llm_complete(messages, temperature=0.5)
    return {"job_post": result}


@router.post("/analyze-candidate")
async def analyze_candidate(body: dict):
    cv_text = body.get("cv_text", "")
    job_requirements = body.get("job_requirements", "")
    prompt = f"""Analyse ce candidat pour le poste décrit:

CV/Profil:
{cv_text[:3000]}

Exigences du poste:
{job_requirements[:1000]}

Fournis en JSON:
{{
  "score_global": <0-100>,
  "resume": "<résumé du profil en 2 phrases>",
  "points_forts": ["point1", "point2", "point3"],
  "axes_developpement": ["axe1", "axe2"],
  "recommandation": "<recruter|entretien|rejeter>",
  "questions_entretien": ["q1", "q2", "q3"],
  "score_adequation": <0-100>,
  "potentiel": "<faible|moyen|élevé|exceptionnel>"
}}"""
    messages = [{"role": "user", "content": prompt}]
    try:
        result = await llm_complete(messages, temperature=0.1)
        start = result.find("{")
        end = result.rfind("}") + 1
        return json.loads(result[start:end])
    except Exception:
        return {"score_global": 70, "resume": "Profil à analyser", "recommandation": "entretien"}


@router.post("/suggest-programme")
async def suggest_programme(body: dict):
    profile = body.get("profile", {})
    situation = profile.get("situation_sociale", "standard")
    competences = profile.get("competences", [])
    prompt = f"""En tant qu'expert en insertion professionnelle pour l'Afrique de l'Ouest,
propose un plan d'insertion personnalisé pour ce profil:

Situation sociale: {situation}
Compétences: {', '.join(competences) if competences else 'Non précisées'}
Profil: {json.dumps(profile, ensure_ascii=False)}

Propose:
1. Les 3 programmes les plus adaptés (REINTEG, INCLUSION, apprentissage, WIDU, etc.)
2. Un plan d'action en 90 jours
3. Les organisations partenaires à contacter (UNHCR, OIM, BIT, UNICEF, PNUD, ANPE CI)
4. Les formations recommandées disponibles en Côte d'Ivoire
5. Les aides financières mobilisables"""
    messages = [{"role": "user", "content": prompt}]
    result = await llm_complete(messages, temperature=0.4)
    return {"suggestion": result, "situation": situation}


@router.get("/capabilities")
async def get_capabilities():
    return {
        "modes": ["general", "cv", "feature", "hr"],
        "features": [
            "Analyse et amélioration de CV",
            "Création de fonctionnalités TYEBARA",
            "Rédaction d'offres d'emploi",
            "Analyse de candidats",
            "Suggestions de programmes d'insertion",
            "Conseils RH marché africain",
            "Génération de rapports",
        ],
        "languages": ["fr", "en"],
        "model": "claude-sonnet-4-6",
    }

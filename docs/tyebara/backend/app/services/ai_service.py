"""TYEBARA — Service IA : LLM Gateway + Scoring 6 dimensions"""
import json
import re
import httpx
import asyncio
from typing import Dict, Any, List, Optional
from ..config import (
    LLM_PROVIDER, LLM_MODEL, OLLAMA_URL,
    ANTHROPIC_API_KEY, GROQ_API_KEY, OPENAI_API_KEY, DEEPSEEK_KEY,
    SCORE_WEIGHTS, SCORE_TOP_MATCH, SCORE_BON_MATCH, SCORE_PARTIEL
)

GROQ_BASE     = "https://api.groq.com/openai/v1"
OPENAI_BASE   = "https://api.openai.com/v1"
DEEPSEEK_BASE = "https://api.deepseek.com"
CLAUDE_BASE   = "https://api.anthropic.com/v1"


# ── LLM Gateway ─────────────────────────────────────────────────────────────

async def llm_complete(messages: List[Dict], model: str = None, temperature: float = 0.1) -> str:
    """Appel LLM unifié — Claude en priorité, fallback automatique."""
    provider = LLM_PROVIDER
    m = model or LLM_MODEL
    try:
        if provider == "claude":
            return await _claude_complete(messages, m, temperature)
        elif provider == "ollama":
            return await _ollama_complete(messages, m, temperature)
        elif provider == "groq":
            return await _openai_compat_complete(messages, m, GROQ_BASE, GROQ_API_KEY, temperature)
        elif provider == "openai":
            return await _openai_compat_complete(messages, m, OPENAI_BASE, OPENAI_API_KEY, temperature)
        elif provider == "deepseek":
            return await _openai_compat_complete(messages, m, DEEPSEEK_BASE + "/v1", DEEPSEEK_KEY, temperature)
    except Exception as e:
        # Fallback Ollama local
        try:
            return await _ollama_complete(messages, "llama3.2:3b", temperature)
        except Exception:
            raise RuntimeError(f"LLM indisponible ({provider}: {e})")


async def _claude_complete(messages: List[Dict], model: str, temperature: float) -> str:
    """Appel API Anthropic Claude."""
    if not ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY non configurée")
    # Séparer le system message
    system = ""
    user_messages = []
    for m in messages:
        if m["role"] == "system":
            system = m["content"]
        else:
            user_messages.append(m)
    payload = {
        "model": model,
        "max_tokens": 4096,
        "temperature": temperature,
        "messages": user_messages,
    }
    if system:
        payload["system"] = system
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(
            f"{CLAUDE_BASE}/messages",
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json=payload,
        )
        r.raise_for_status()
        return r.json()["content"][0]["text"]


async def _ollama_complete(messages: List[Dict], model: str, temperature: float) -> str:
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature, "num_predict": 2000},
    }
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(f"{OLLAMA_URL}/api/chat", json=payload)
        r.raise_for_status()
        return r.json()["message"]["content"]


async def _openai_compat_complete(messages, model, base_url, api_key, temperature) -> str:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": 2000}
    async with httpx.AsyncClient(timeout=60) as client:
        # Essai avec response_format JSON
        try:
            r = await client.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json={**payload, "response_format": {"type": "json_object"}},
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception:
            r = await client.post(f"{base_url}/chat/completions", headers=headers, json=payload)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]


async def score_employabilite(demandeur) -> float:
    """Calcule un score d'employabilité 0-100 par IA pour un demandeur."""
    prompt = f"""Tu es un expert en emploi africain. Évalue l'employabilité de ce profil sur 100.
Prends en compte: compétences, expérience, formation, langues, mobilité, situation sociale.
Réponds UNIQUEMENT avec un JSON: {{"score": <nombre 0-100>, "points_forts": ["..."], "axes_amelioration": ["..."]}}

Profil:
- Nom: {getattr(demandeur, 'nom', '')} {getattr(demandeur, 'prenom', '')}
- Métier cible: {getattr(demandeur, 'metier_cible', '')}
- Années d'expérience: {getattr(demandeur, 'annees_exp', 0)}
- Niveau d'études: {getattr(demandeur, 'niveau_etudes', '')}
- Langues: {getattr(demandeur, 'langues', [])}
- Compétences: {getattr(demandeur, 'competences', [])}
- Situation: {getattr(demandeur, 'situation_sociale', 'standard')}
- Mobilité: {getattr(demandeur, 'mobilite', 'locale')}"""
    try:
        messages = [
            {"role": "system", "content": "Tu es un expert RH spécialisé en marché de l'emploi africain."},
            {"role": "user", "content": prompt},
        ]
        raw = await llm_complete(messages, temperature=0.1)
        data = _extract_json(raw)
        return float(data.get("score", 50))
    except Exception:
        return 50.0


def _extract_json(text: str) -> Dict:
    """Extrait un JSON depuis une réponse LLM — robuste aux préfixes/suffixes."""
    text = text.strip()
    # Cherche bloc ```json … ```
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if m:
        text = m.group(1).strip()
    # Cherche premier { … }
    m = re.search(r"\{[\s\S]*\}", text)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            pass
    raise ValueError(f"Impossible d'extraire JSON depuis: {text[:200]}")


# ── Parsing CV ───────────────────────────────────────────────────────────────

PARSE_PROMPT = """Tu es un expert RH. Extrait les informations du CV suivant en JSON UNIQUEMENT.
Format requis (respecte exactement ces clés) :
{
  "nom": "...",
  "email": "...",
  "telephone": "...",
  "localisation": "...",
  "titre_professionnel": "...",
  "competences_techniques": ["...", "..."],
  "competences_soft": ["...", "..."],
  "langues": [{"langue": "...", "niveau": "..."}],
  "experience": [{"poste": "...", "entreprise": "...", "duree": "...", "description": "..."}],
  "formation": [{"diplome": "...", "etablissement": "...", "annee": "..."}],
  "certifications": ["..."],
  "summary": "Résumé professionnel en 2 phrases"
}
Ne retourne que le JSON, sans explication.
CV à analyser:
"""

async def parse_cv_with_llm(cv_text: str) -> Dict:
    messages = [
        {"role": "system", "content": "Tu es un parseur CV expert. Réponds uniquement en JSON valide."},
        {"role": "user", "content": PARSE_PROMPT + cv_text[:8000]},
    ]
    result = await llm_complete(messages, temperature=0.0)
    try:
        return _extract_json(result)
    except Exception:
        return {"raw": cv_text[:500], "competences_techniques": [], "experience": [], "formation": []}


# ── Scoring 6 dimensions ─────────────────────────────────────────────────────

SCORING_PROMPT = """Tu es un expert en recrutement RH. Évalue ce candidat pour ce poste.

PROFIL CANDIDAT:
{cv_summary}

FICHE DE POSTE:
{jd_text}

Évalue chaque dimension sur 100 et fournis des explications courtes.
Réponds UNIQUEMENT en JSON avec exactement ce format:
{{
  "competences_techniques": {{
    "score": 0-100,
    "justification": "..."
  }},
  "experience_pertinente": {{
    "score": 0-100,
    "justification": "..."
  }},
  "formation": {{
    "score": 0-100,
    "justification": "..."
  }},
  "culture_fit": {{
    "score": 0-100,
    "justification": "..."
  }},
  "potentiel_evolution": {{
    "score": 0-100,
    "justification": "..."
  }},
  "communication_leadership": {{
    "score": 0-100,
    "justification": "..."
  }},
  "points_forts": ["point 1", "point 2", "point 3"],
  "points_faibles": ["lacune 1", "lacune 2"],
  "questions_entretien": [
    "Question technique : ...",
    "Question expérience : ...",
    "Question motivation : ...",
    "Question comportementale : ..."
  ],
  "plan_onboarding": [
    "Semaine 1-2: ...",
    "Mois 1: ...",
    "Mois 2-3: ..."
  ],
  "resume_global": "Synthèse en 2 phrases du profil pour ce poste."
}}"""


def _cv_summary(structured: Dict, raw_text: str) -> str:
    """Génère un résumé structuré du CV pour le prompt."""
    if not structured:
        return raw_text[:3000]
    parts = []
    if structured.get("nom"):
        parts.append(f"Nom: {structured['nom']}")
    if structured.get("titre_professionnel"):
        parts.append(f"Titre: {structured['titre_professionnel']}")
    skills = structured.get("competences_techniques", [])
    if skills:
        parts.append(f"Compétences: {', '.join(skills[:15])}")
    exp = structured.get("experience", [])
    if exp:
        exp_lines = [f"- {e.get('poste','')} chez {e.get('entreprise','')} ({e.get('duree','')})" for e in exp[:5]]
        parts.append("Expérience:\n" + "\n".join(exp_lines))
    formation = structured.get("formation", [])
    if formation:
        f_lines = [f"- {f.get('diplome','')} — {f.get('etablissement','')}" for f in formation[:3]]
        parts.append("Formation:\n" + "\n".join(f_lines))
    return "\n".join(parts) if parts else raw_text[:3000]


async def score_match(cv_structured: Dict, cv_raw: str, jd_text: str) -> Dict[str, Any]:
    """Score un CV contre une fiche de poste — retourne les 6 dimensions + rapport complet."""
    cv_summary = _cv_summary(cv_structured, cv_raw)
    prompt = SCORING_PROMPT.format(cv_summary=cv_summary[:3000], jd_text=jd_text[:3000])
    messages = [
        {"role": "system", "content": "Tu es un expert RH qui évalue des candidatures. Réponds en JSON valide uniquement."},
        {"role": "user", "content": prompt},
    ]
    raw = await llm_complete(messages, temperature=0.1)
    try:
        data = _extract_json(raw)
    except Exception:
        return _default_scores()

    def _s(key):
        d = data.get(key, {})
        if isinstance(d, dict):
            return float(d.get("score", 50))
        return float(d) if d else 50.0

    scores = {
        "competences_techniques":   _s("competences_techniques"),
        "experience_pertinente":    _s("experience_pertinente"),
        "formation":                _s("formation"),
        "culture_fit":              _s("culture_fit"),
        "potentiel_evolution":      _s("potentiel_evolution"),
        "communication_leadership": _s("communication_leadership"),
    }

    global_score = sum(scores[k] * SCORE_WEIGHTS[k] for k in SCORE_WEIGHTS)

    if global_score >= SCORE_TOP_MATCH:
        recommendation = "TOP_MATCH"
    elif global_score >= SCORE_BON_MATCH:
        recommendation = "BON_MATCH"
    elif global_score >= SCORE_PARTIEL:
        recommendation = "MATCH_PARTIEL"
    else:
        recommendation = "NON_RECOMMANDE"

    def _get_just(key):
        d = data.get(key, {})
        return d.get("justification", "") if isinstance(d, dict) else ""

    return {
        **scores,
        "global_score":           round(global_score, 1),
        "recommendation":         recommendation,
        "justification":          data.get("resume_global", ""),
        "points_forts":           data.get("points_forts", []),
        "points_faibles":         data.get("points_faibles", []),
        "questions_entretien":    data.get("questions_entretien", []),
        "plan_onboarding":        data.get("plan_onboarding", []),
        "justifications": {
            k: _get_just(k) for k in scores
        },
    }


def _default_scores():
    return {
        "competences_techniques": 50, "experience_pertinente": 50,
        "formation": 50, "culture_fit": 50, "potentiel_evolution": 50,
        "communication_leadership": 50, "global_score": 50,
        "recommendation": "MATCH_PARTIEL", "justification": "Scoring en attente",
        "points_forts": [], "points_faibles": [],
        "questions_entretien": [], "plan_onboarding": [], "justifications": {},
    }


# ── Career Score ─────────────────────────────────────────────────────────────

async def compute_career_score(cv_structured: Dict, cv_raw: str) -> Dict:
    """Calcule le Career Score et génère le Digital Career Passport."""
    messages = [
        {"role": "system", "content": "Tu es un expert carrière. Réponds uniquement en JSON."},
        {"role": "user", "content": f"""Analyse ce profil et génère un Career Score sur 100.

PROFIL:
{_cv_summary(cv_structured, cv_raw)[:3000]}

Réponds en JSON:
{{
  "career_score": 0-100,
  "niveau": "Junior|Confirmé|Senior|Expert",
  "specialite_principale": "...",
  "points_forts": ["...", "...", "..."],
  "gaps": ["lacune 1", "lacune 2"],
  "recommandations": ["recommandation 1", "recommandation 2", "recommandation 3"],
  "secteurs_recommandes": ["...", "..."],
  "skills_map": {{"Python": 80, "Leadership": 60}},
  "summary": "Résumé en 3 phrases de la trajectoire."
}}"""},
    ]
    raw = await llm_complete(messages, temperature=0.1)
    try:
        return _extract_json(raw)
    except Exception:
        return {"career_score": 50, "niveau": "Confirmé", "points_forts": [], "gaps": [], "recommandations": []}


# ── Modèles disponibles ──────────────────────────────────────────────────────

async def list_ollama_models() -> List[str]:
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get(f"{OLLAMA_URL}/api/tags")
            models = r.json().get("models", [])
            return [m["name"] for m in models]
    except Exception:
        return []

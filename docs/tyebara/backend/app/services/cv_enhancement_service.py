"""TYEBARA — CV Enhancement Service with AI templates."""
import json
from typing import Dict, List, Optional
from .ai_service import llm_complete

CV_TEMPLATES = {
    "harvard": {
        "name": "Template Harvard Classique",
        "description": "Format académique et professionnel, idéal pour cadres et diplômés",
        "structure": ["Informations personnelles", "Résumé professionnel", "Expérience", "Formation", "Compétences", "Langues", "Certifications"],
        "tone": "formel, structuré, académique",
        "keywords": "résultats chiffrés, leadership, impact",
    },
    "ats_pro": {
        "name": "Template ATS-Pro",
        "description": "Optimisé pour les systèmes ATS des grandes entreprises africaines et internationales",
        "structure": ["Contact", "Profil ATS", "Compétences clés", "Expérience professionnelle", "Formation", "Certifications"],
        "tone": "concis, mots-clés sectoriels, scannable",
        "keywords": "mots-clés métier, verbes d'action, compétences techniques",
    },
    "international": {
        "name": "Template International OI",
        "description": "Format ONU/UNHCR/OIM pour candidatures à des organisations internationales",
        "structure": ["Personal Information", "Objective", "Education", "Professional Experience", "UN Languages", "Skills", "References"],
        "tone": "bilingue FR/EN, humanitaire, développement",
        "keywords": "P11 UN format, impact humanitarian, multilateral experience",
    },
    "executif": {
        "name": "Template Exécutif Senior",
        "description": "Pour directeurs, DG, PDG — focus leadership et vision stratégique",
        "structure": ["Profil Dirigeant", "Vision & Leadership", "Réalisations stratégiques", "Parcours", "Formation", "Gouvernance"],
        "tone": "stratégique, vision, transformation",
        "keywords": "P&L, ROI, transformation organisationnelle, board",
    },
    "digital": {
        "name": "Template Digital & Tech",
        "description": "Pour profils IT, développeurs, data scientists, digital marketers",
        "structure": ["Contact & Links", "Tech Stack", "Projets & GitHub", "Expérience", "Formation", "Certifications IT"],
        "tone": "moderne, technique, portfolio-driven",
        "keywords": "stack technique, GitHub, projets open source, certifications cloud",
    },
}


async def analyze_cv_quality(cv_text: str) -> Dict:
    prompt = f"""Analyse ce CV en français et donne une évaluation experte:

CV:
{cv_text[:3000]}

Réponds UNIQUEMENT en JSON:
{{
  "score_global": <0-100>,
  "points_forts": ["point1", "point2", "point3"],
  "points_faibles": ["faiblesse1", "faiblesse2", "faiblesse3"],
  "mots_cles_manquants": ["mot1", "mot2", "mot3"],
  "recommandation_template": "<harvard|ats_pro|international|executif|digital>",
  "raison_template": "<pourquoi ce template>",
  "score_ats": <0-100>,
  "score_contenu": <0-100>,
  "score_presentation": <0-100>
}}"""
    messages = [{"role": "user", "content": prompt}]
    try:
        result = await llm_complete(messages, temperature=0.1)
        start = result.find("{")
        end = result.rfind("}") + 1
        return json.loads(result[start:end])
    except Exception:
        return {"score_global": 60, "points_forts": [], "points_faibles": [], "recommandation_template": "ats_pro"}


async def enhance_cv(cv_text: str, template_key: str, job_title: Optional[str] = None, language: str = "fr") -> Dict:
    template = CV_TEMPLATES.get(template_key, CV_TEMPLATES["ats_pro"])
    job_context = f"pour le poste de {job_title}" if job_title else "pour optimiser les chances d'emploi"
    lang_instruction = "Réponds en français" if language == "fr" else "Respond in both French and English (bilingual)"

    system = f"""Tu es un expert RH et coach en carrière spécialisé dans le marché africain (Côte d'Ivoire, Afrique de l'Ouest) et international.
Tu améliores les CVs {job_context} en utilisant le {template["name"]}.
Ton style est: {template["tone"]}.
Mots-clés à intégrer: {template["keywords"]}.
{lang_instruction}."""

    structure_str = "\n".join(f"- {s}" for s in template["structure"])
    prompt = f"""Améliore et restructure ce CV selon le {template["name"]}.

CV ORIGINAL:
{cv_text[:4000]}

Structure cible:
{structure_str}

Fournis:
1. Le CV amélioré complet (sections bien formatées)
2. Un résumé des améliorations apportées
3. 5 conseils personnalisés supplémentaires

Format de réponse:
---CV_AMELIORE---
[CV complet ici]
---AMELIORATIONS---
[Liste des améliorations]
---CONSEILS---
[5 conseils]"""

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]
    result = await llm_complete(messages, temperature=0.3)
    parts = result.split("---")
    cv_improved = ""
    ameliorations = ""
    conseils = ""
    for i, part in enumerate(parts):
        if "CV_AMELIORE" in part and i + 1 < len(parts):
            cv_improved = parts[i + 1].strip()
        elif "AMELIORATIONS" in part and i + 1 < len(parts):
            ameliorations = parts[i + 1].strip()
        elif "CONSEILS" in part and i + 1 < len(parts):
            conseils = parts[i + 1].strip()
    return {
        "template": template,
        "cv_original": cv_text,
        "cv_ameliore": cv_improved or result,
        "ameliorations": ameliorations,
        "conseils": conseils,
        "job_title": job_title,
    }


async def generate_cover_letter(cv_text: str, job_title: str, company: str, language: str = "fr") -> str:
    lang = "en français" if language == "fr" else "en français et en anglais (bilingue)"
    prompt = f"""Rédige une lettre de motivation professionnelle {lang} pour:
Poste: {job_title}
Entreprise: {company}

Basée sur ce CV:
{cv_text[:2000]}

La lettre doit être:
- Personnalisée et spécifique au poste
- 3 paragraphes: accroche, valeur ajoutée, conclusion
- Ton professionnel adapté au marché ivoirien/africain
- Maximum 350 mots"""
    messages = [{"role": "user", "content": prompt}]
    return await llm_complete(messages, temperature=0.4)


async def optimize_for_job(cv_text: str, job_description: str) -> Dict:
    prompt = f"""Analyse la correspondance entre ce CV et cette offre d'emploi.

CV:
{cv_text[:2000]}

OFFRE:
{job_description[:1500]}

Fournis en JSON:
{{
  "score_match": <0-100>,
  "competences_correspondantes": ["comp1", "comp2"],
  "competences_manquantes": ["comp1", "comp2"],
  "suggestions_adaptation": ["suggestion1", "suggestion2", "suggestion3"],
  "mots_cles_a_ajouter": ["mot1", "mot2", "mot3"],
  "points_a_mettre_en_avant": ["point1", "point2"]
}}"""
    messages = [{"role": "user", "content": prompt}]
    try:
        result = await llm_complete(messages, temperature=0.1)
        start = result.find("{")
        end = result.rfind("}") + 1
        return json.loads(result[start:end])
    except Exception:
        return {"score_match": 70, "competences_correspondantes": [], "competences_manquantes": []}


def get_templates_list() -> List[Dict]:
    return [
        {"key": k, "name": v["name"], "description": v["description"]}
        for k, v in CV_TEMPLATES.items()
    ]

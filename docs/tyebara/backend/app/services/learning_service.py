"""TYEBARA — Service d'apprentissage continu
Améliore les prompts IA à partir des feedbacks recruteurs.
"""
import json
from datetime import datetime
from pathlib import Path
from sqlalchemy import select, func
from ..database import AsyncSessionLocal
from ..models.db_models import Match, Feedback

DATA_DIR = Path(__file__).parent.parent.parent.parent / "data"
PROMPTS_FILE = DATA_DIR / "learned_prompts.json"
INSTRUCTIONS_FILE = DATA_DIR / "custom_instructions.json"
DATA_DIR.mkdir(exist_ok=True)


def load_custom_instructions() -> dict:
    if INSTRUCTIONS_FILE.exists():
        return json.loads(INSTRUCTIONS_FILE.read_text(encoding="utf-8"))
    return {
        "secteur": "",
        "valeurs_entreprise": "",
        "criteres_prioritaires": "",
        "criteres_eliminatoires": "",
        "style_management": "",
        "contexte_marche": "",
        "instructions_libres": "",
    }


def save_custom_instructions(data: dict):
    INSTRUCTIONS_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_learned_prompts() -> dict:
    if PROMPTS_FILE.exists():
        return json.loads(PROMPTS_FILE.read_text(encoding="utf-8"))
    return {"version": 0, "adjustments": {}, "examples_good": [], "examples_bad": []}


def save_learned_prompts(data: dict):
    PROMPTS_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


async def record_feedback(match_id: int, rating: int, comment: str = ""):
    """Enregistre un feedback recruteur et met à jour l'apprentissage."""
    async with AsyncSessionLocal() as session:
        match = await session.get(Match, match_id)
        if not match:
            return False

        fb = Feedback(
            match_id=match_id,
            rating=rating,
            comment=comment,
            created_at=datetime.utcnow(),
        )
        session.add(fb)

        # Mettre à jour le score de confiance du match
        match.recruiter_rating = rating
        match.recruiter_comment = comment
        await session.commit()

        # Mettre à jour les prompts appris
        await _update_learned_prompts(session, match, rating, comment)
        return True


async def _update_learned_prompts(session, match, rating: int, comment: str):
    """Adapte les paramètres de scoring basé sur les feedbacks."""
    data = load_learned_prompts()
    instructions = load_custom_instructions()

    example = {
        "score_ia": match.global_score,
        "rating_recruteur": rating,
        "job_title": match.job.title if match.job else "?",
        "recommendation": match.recommendation,
        "comment": comment,
        "timestamp": datetime.utcnow().isoformat(),
    }

    if rating >= 4:  # Bon match
        data["examples_good"].append(example)
        data["examples_good"] = data["examples_good"][-20:]  # Garder 20 max
    elif rating <= 2:  # Mauvais match
        data["examples_bad"].append(example)
        data["examples_bad"] = data["examples_bad"][-20:]

    # Calculer le biais d'ajustement
    good_scores = [e["score_ia"] for e in data["examples_good"]]
    bad_scores = [e["score_ia"] for e in data["examples_bad"]]

    if good_scores and bad_scores:
        avg_good = sum(good_scores) / len(good_scores)
        avg_bad = sum(bad_scores) / len(bad_scores)
        # Si l'IA sur-évalue les mauvais matches → ajuster le seuil
        data["adjustments"]["score_threshold"] = round((avg_good + avg_bad) / 2)
        data["adjustments"]["calibration_note"] = (
            f"Basé sur {len(good_scores)} bons et {len(bad_scores)} mauvais matches"
        )

    data["version"] += 1
    data["last_updated"] = datetime.utcnow().isoformat()
    save_learned_prompts(data)


def build_improved_prompt(base_prompt: str) -> str:
    """Enrichit un prompt avec les instructions personnalisées et l'apprentissage."""
    instructions = load_custom_instructions()
    learned = load_learned_prompts()

    additions = []

    if instructions.get("secteur"):
        additions.append(f"Secteur d'activité: {instructions['secteur']}")
    if instructions.get("valeurs_entreprise"):
        additions.append(f"Valeurs de l'entreprise: {instructions['valeurs_entreprise']}")
    if instructions.get("criteres_prioritaires"):
        additions.append(f"Critères PRIORITAIRES: {instructions['criteres_prioritaires']}")
    if instructions.get("criteres_eliminatoires"):
        additions.append(f"Critères ÉLIMINATOIRES: {instructions['criteres_eliminatoires']}")
    if instructions.get("style_management"):
        additions.append(f"Style de management: {instructions['style_management']}")
    if instructions.get("contexte_marche"):
        additions.append(f"Contexte marché local: {instructions['contexte_marche']}")
    if instructions.get("instructions_libres"):
        additions.append(f"Instructions spéciales: {instructions['instructions_libres']}")

    # Exemples d'apprentissage
    if learned.get("examples_good"):
        ex = learned["examples_good"][-3:]
        additions.append(
            "Exemples de BONS matchs validés par les recruteurs: "
            + "; ".join([f"score {e['score_ia']}% pour {e['job_title']}" for e in ex])
        )
    if learned.get("examples_bad"):
        ex = learned["examples_bad"][-3:]
        additions.append(
            "Exemples de MAUVAIS matchs rejetés par les recruteurs: "
            + "; ".join([f"score {e['score_ia']}% pour {e['job_title']}" for e in ex])
        )

    if not additions:
        return base_prompt

    context = "\n\nCONTEXTE SPÉCIFIQUE À CET EMPLOYEUR:\n" + "\n".join(
        [f"- {a}" for a in additions]
    )
    return base_prompt + context


async def get_learning_stats() -> dict:
    """Retourne les statistiques d'apprentissage."""
    learned = load_learned_prompts()
    instructions = load_custom_instructions()

    filled = sum(1 for v in instructions.values() if v)

    return {
        "version_apprentissage": learned.get("version", 0),
        "bons_matchs_enregistres": len(learned.get("examples_good", [])),
        "mauvais_matchs_enregistres": len(learned.get("examples_bad", [])),
        "instructions_personnalisees": filled,
        "derniere_mise_a_jour": learned.get("last_updated", "jamais"),
        "ajustements": learned.get("adjustments", {}),
    }

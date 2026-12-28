"""TYEBARA — Service Intelligence Marché & Alertes Recrutement
Standards SPE européens (France Travail, ANPE-CI, DARES)
Meilleures pratiques cabinets privés (Michael Page, Hays, Manpower)
"""
import json
import asyncio
from datetime import datetime, timedelta
from typing import Optional
from .ai_service import llm_complete

# ─── Données marché Côte d'Ivoire 2026 ───────────────────────────────────────
SECTEURS_TENDANCES = {
    "COMMERCE": {
        "tension": 0.72, "croissance_prev": 8.5, "salaire_moyen": 320000,
        "profils_demandes": ["Commercial terrain", "Responsable ventes", "Agent commercial"],
        "top_entreprises": ["CFAO", "CDCI", "Prosuma", "Carrefour CI"],
        "outlook": "Forte demande, marché tendu"
    },
    "INFORMATION ET COMMUNICATION": {
        "tension": 0.91, "croissance_prev": 15.2, "salaire_moyen": 650000,
        "profils_demandes": ["Développeur web", "Data analyst", "Chef de projet IT"],
        "top_entreprises": ["Orange CI", "MTN CI", "Moov Africa", "NSIA Technologies"],
        "outlook": "Pénurie critique de talents tech"
    },
    "ACTIVITES DE FABRICATION": {
        "tension": 0.58, "croissance_prev": 5.1, "salaire_moyen": 280000,
        "profils_demandes": ["Technicien maintenance", "Ouvrier qualifié", "Responsable production"],
        "top_entreprises": ["SIR", "Brasseries", "SOTICI", "SAF-CACAO"],
        "outlook": "Croissance stable"
    },
    "CONSTRUCTION": {
        "tension": 0.65, "croissance_prev": 12.3, "salaire_moyen": 350000,
        "profils_demandes": ["Ingénieur BTP", "Chef de chantier", "Métreur"],
        "top_entreprises": ["Bouygues CI", "BNETD", "Setap BTP", "FDR Construction"],
        "outlook": "Fort dynamisme infrastructure"
    },
    "TRANSPORTS ET ENTREPOSAGE": {
        "tension": 0.61, "croissance_prev": 7.8, "salaire_moyen": 310000,
        "profils_demandes": ["Chauffeur poids lourd", "Logisticien", "Agent transit"],
        "top_entreprises": ["SDV Bolloré", "Maersk CI", "CIE-Transport", "SITARAIL"],
        "outlook": "Corridor régional en expansion"
    },
    "AGRICULTURE, SYLVICULTURE ET PECHE": {
        "tension": 0.45, "croissance_prev": 4.2, "salaire_moyen": 220000,
        "profils_demandes": ["Agronome", "Technicien cacaoyer", "Agent terrain"],
        "top_entreprises": ["OLAM CI", "SANIA", "PALMCI", "Sucrivoire"],
        "outlook": "Modernisation en cours"
    },
    "ACTIVITÉS SPECIALISEES, SCIENTIFIQUES ET TECHNIQUES": {
        "tension": 0.83, "croissance_prev": 11.5, "salaire_moyen": 580000,
        "profils_demandes": ["Consultant", "Auditeur", "Juriste d'affaires", "Expert-comptable"],
        "top_entreprises": ["Deloitte CI", "EY CI", "PwC CI", "KPMG CI"],
        "outlook": "Très forte demande profils qualifiés"
    }
}

# Standards ROME-CI (codes métiers adaptés Afrique)
CODES_ROME_CI = {
    "M1502": "Développement RH",
    "M1501": "Recrutement",
    "K1402": "Conseil emploi et insertion",
    "M1505": "Information et communication RH",
    "N1301": "Conception logistique",
    "M1707": "Relation clients et ventes",
    "F1101": "Architecture et ingénierie BTP",
    "H2101": "Fabrication et production industrielle",
    "D1402": "Commerce distribution",
}

# Niveaux de tension marché
TENSION_LABELS = {
    (0.0, 0.5): ("🟢 Marché équilibré", "Offre = Demande"),
    (0.5, 0.7): ("🟡 Marché actif", "Légère pression"),
    (0.7, 0.85): ("🟠 Marché tendu", "Pénurie modérée"),
    (0.85, 1.0): ("🔴 Marché critique", "Pénurie sévère"),
}

def get_tension_label(score: float) -> dict:
    for (lo, hi), (label, desc) in TENSION_LABELS.items():
        if lo <= score < hi:
            return {"label": label, "desc": desc, "score": round(score * 100)}
    return {"label": "🔴 Marché critique", "desc": "Pénurie sévère", "score": 100}

async def get_market_overview() -> dict:
    """Vue d'ensemble du marché de l'emploi CI — standard DARES adapté"""
    secteurs_data = []
    for secteur, data in SECTEURS_TENDANCES.items():
        t = get_tension_label(data["tension"])
        secteurs_data.append({
            "secteur": secteur,
            "tension": t,
            "croissance_prevue": f"+{data['croissance_prev']}%",
            "salaire_moyen_fcfa": data["salaire_moyen"],
            "profils_demandes": data["profils_demandes"][:3],
            "outlook": data["outlook"]
        })

    return {
        "date_maj": datetime.now().isoformat(),
        "marche_global": {
            "taux_emploi_formel": "17%",
            "population_active": "10.2M",
            "offres_actives_estimees": 12400,
            "cv_en_attente": 85000,
            "ratio_offre_demande": "1:6.8"
        },
        "secteurs": sorted(secteurs_data, key=lambda x: x["tension"]["score"], reverse=True),
        "tendances_2026": [
            "🤖 Digitalisation accélérée (IA, Fintech, E-commerce)",
            "🌍 Hub régional CEDEAO: +35% flux emplois transfrontaliers",
            "🏗️ Plan National de Développement PND: 450k emplois formels d'ici 2030",
            "👥 Insertion jeunes: priorité FDFP + programmes OI",
            "📱 Économie informelle: 83% — formalisation en cours"
        ],
        "alertes_strategiques": [
            {"type": "penurie", "secteur": "Tech/IT", "urgence": "CRITIQUE", "action": "Sourcing hors CI"},
            {"type": "opportunite", "secteur": "BTP", "urgence": "ÉLEVÉE", "action": "Volume à saisir"},
            {"type": "evenement", "titre": "Salon Emploi AEJ Q1 2026", "date": "Mars 2026"},
        ]
    }

async def get_salary_benchmark(poste: str, secteur: str = "", niveau: str = "junior") -> dict:
    """Benchmark salaires — standards Hays Salary Guide adapté CI"""
    prompt = f"""Tu es expert RH spécialisé marché emploi Côte d'Ivoire (Hays, Michael Page niveau).
Donne le benchmark salarial complet pour: Poste="{poste}", Secteur="{secteur}", Niveau="{niveau}"

Réponds en JSON strictement:
{{
  "poste": "{poste}",
  "niveau": "{niveau}",
  "salaire_brut_fcfa": {{
    "minimum": 0,
    "médian": 0,
    "maximum": 0,
    "référence_europe_eur": 0
  }},
  "avantages_typiques": ["liste", "des", "avantages"],
  "compétences_premium": ["compétence+30%", "compétence+20%"],
  "tendance": "hausse/stable/baisse",
  "note_marché": "texte court"
}}"""
    result = await llm_complete(prompt, temperature=0.3)
    try:
        import re
        m = re.search(r'\{.*\}', result, re.DOTALL)
        if m:
            return json.loads(m.group())
    except Exception:
        pass
    return {"poste": poste, "note_marché": result}

async def predict_recruitment_needs(secteur: str, horizon_mois: int = 6) -> dict:
    """Prévision besoins recrutement — méthode Manpower Workforce Planning"""
    data = SECTEURS_TENDANCES.get(secteur, {})
    prompt = f"""Expert en workforce planning (méthode Manpower Group) pour Côte d'Ivoire.

Secteur: {secteur}
Données actuelles: croissance={data.get('croissance_prev',5)}%, tension={data.get('tension',0.6)}, 
profils demandés={data.get('profils_demandes', [])}
Horizon: {horizon_mois} mois

Génère une prévision structurée JSON:
{{
  "horizon_mois": {horizon_mois},
  "volume_recrutements_prevu": 0,
  "profils_prioritaires": [
    {{"titre": "...", "volume": 0, "urgence": "haute/moyenne/faible", "salaire_cible": 0}}
  ],
  "facteurs_risque": ["facteur1", "facteur2"],
  "recommandations_sourcing": ["action1", "action2"],
  "score_confiance": 0
}}"""
    result = await llm_complete(prompt, temperature=0.4)
    try:
        import re
        m = re.search(r'\{.*\}', result, re.DOTALL)
        if m:
            return json.loads(m.group())
    except Exception:
        pass
    return {"secteur": secteur, "prevision": result}

async def generate_recruitment_alert(entreprise: dict, type_alerte: str = "auto") -> dict:
    """Génère une alerte recrutement personnalisée pour une entreprise"""
    prompt = f"""Tu es consultant RH expert (niveau Robert Half / Michael Page) spécialisé CI.

Entreprise: {entreprise.get('nom')} | Secteur: {entreprise.get('secteur')} 
Score SPE: {entreprise.get('score_spe')} | Profils: {entreprise.get('profils_cibles')}
Statut: {entreprise.get('statut_prosp')} | Segmentation: {entreprise.get('segmentation')}

Génère une alerte recrutement JSON:
{{
  "type": "opportunite_placement|urgent|suivi|evenement",
  "priorite": 1-5,
  "titre": "titre court",
  "message": "message action à faire",
  "action_recommandee": "action précise conseiller AEJ",
  "delai_jours": 0,
  "profils_a_proposer": ["profil1", "profil2"]
}}"""
    result = await llm_complete(prompt, temperature=0.5)
    try:
        import re
        m = re.search(r'\{.*\}', result, re.DOTALL)
        if m:
            data = json.loads(m.group())
            data["entreprise"] = entreprise.get("nom")
            data["date"] = datetime.now().isoformat()
            return data
    except Exception:
        pass
    return {"entreprise": entreprise.get("nom"), "message": result, "date": datetime.now().isoformat()}

async def get_spe_matching_standards() -> dict:
    """Standards IA de matching approuvés par SPE européens (France Travail, ANPE-CI)"""
    return {
        "referentiel": "FNER-3 AEJ / Standards France Travail adaptés CI",
        "criteres_matching": [
            {"critere": "Compétences métier (ROME-CI)", "poids": 35, "obligatoire": True},
            {"critere": "Niveau formation", "poids": 20, "obligatoire": True},
            {"critere": "Expérience secteur", "poids": 15, "obligatoire": False},
            {"critere": "Localisation / mobilité", "poids": 10, "obligatoire": False},
            {"critere": "Situation sociale", "poids": 10, "obligatoire": False},
            {"critere": "Soft skills validés", "poids": 10, "obligatoire": False},
        ],
        "seuils": {
            "match_parfait": 85,
            "bon_match": 70,
            "match_possible": 55,
            "rejet": 40
        },
        "garanties_ethiques": [
            "Anonymisation du genre pour premier tri",
            "Alerte biais discriminatoire automatique",
            "Traçabilité complète décision IA",
            "Droit révision humaine obligatoire"
        ],
        "programmes_integration": [
            "FDFP — Formation continue",
            "AGEFOP — Formation professionnelle",
            "BIT — Programme insertion jeunes",
            "UNHCR — Insertion réfugiés",
        ]
    }

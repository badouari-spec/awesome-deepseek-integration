"""TYEBARA — Router Intelligence Marché, Alertes, Projections"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..services.market_intelligence_service import (
    get_market_overview, get_salary_benchmark,
    predict_recruitment_needs, generate_recruitment_alert,
    get_spe_matching_standards, SECTEURS_TENDANCES
)

router = APIRouter(prefix="/api/intelligence", tags=["intelligence"])

class SalaryRequest(BaseModel):
    poste: str
    secteur: str = ""
    niveau: str = "junior"

class PredictionRequest(BaseModel):
    secteur: str
    horizon_mois: int = 6

class AlertRequest(BaseModel):
    entreprise: dict
    type_alerte: str = "auto"

@router.get("/marche")
async def vue_marche():
    """Vue d'ensemble marché emploi CI — tableau de bord SPE"""
    return await get_market_overview()

@router.get("/secteurs")
async def liste_secteurs():
    """Liste des secteurs avec indicateurs de tension"""
    secteurs = []
    for nom, data in SECTEURS_TENDANCES.items():
        secteurs.append({
            "secteur": nom,
            "tension_score": data["tension"],
            "croissance_prev": data["croissance_prev"],
            "salaire_moyen_fcfa": data["salaire_moyen"],
            "profils": data["profils_demandes"],
            "outlook": data["outlook"]
        })
    return sorted(secteurs, key=lambda x: x["tension_score"], reverse=True)

@router.post("/salaires")
async def benchmark_salaires(req: SalaryRequest):
    """Benchmark salaires — standard Hays Salary Guide CI"""
    return await get_salary_benchmark(req.poste, req.secteur, req.niveau)

@router.post("/previsions")
async def previsions_recrutement(req: PredictionRequest):
    """Prévisions recrutement — Méthode Manpower Workforce Planning"""
    if req.horizon_mois < 1 or req.horizon_mois > 24:
        raise HTTPException(400, "Horizon entre 1 et 24 mois")
    return await predict_recruitment_needs(req.secteur, req.horizon_mois)

@router.post("/alertes/generer")
async def generer_alerte(req: AlertRequest):
    """Génère une alerte recrutement IA pour une entreprise"""
    return await generate_recruitment_alert(req.entreprise, req.type_alerte)

@router.get("/standards-spe")
async def standards_spe():
    """Standards IA matching SPE européens (France Travail adaptés CI)"""
    return await get_spe_matching_standards()

@router.get("/evenements")
async def evenements_emploi():
    """Agenda événements emploi & insertion — Côte d'Ivoire 2026"""
    return {
        "evenements": [
            {
                "titre": "Salon Emploi AEJ — FNER 3",
                "date": "Mars 2026",
                "lieu": "Abidjan, Palais de la Culture",
                "type": "salon",
                "public": "Jeunes demandeurs d'emploi",
                "entreprises_invitees": 275,
                "postes_attendus": 1200
            },
            {
                "titre": "Forum Emploi CGECI",
                "date": "Avril 2026",
                "lieu": "Hôtel Ivoire Abidjan",
                "type": "forum",
                "public": "Cadres et profils qualifiés",
                "entreprises_invitees": 50,
                "postes_attendus": 350
            },
            {
                "titre": "Journée Insertion OIM — Populations vulnérables",
                "date": "Mai 2026",
                "lieu": "Siège OIM Abidjan",
                "type": "insertion",
                "public": "Migrants, réfugiés, retours migration",
                "entreprises_invitees": 20,
                "postes_attendus": 150
            },
            {
                "titre": "Forum Recrutement Tech CI",
                "date": "Juin 2026",
                "lieu": "Cocody, Abidjan",
                "type": "tech",
                "public": "Développeurs, Data, IT",
                "entreprises_invitees": 35,
                "postes_attendus": 200
            },
            {
                "titre": "Salon FDFP — Formation & Insertion",
                "date": "Juillet 2026",
                "lieu": "Treichville, Abidjan",
                "type": "formation",
                "public": "Tous demandeurs d'emploi",
                "entreprises_invitees": 60,
                "postes_attendus": 400
            }
        ],
        "source": "AEJ / FDFP / CGECI / OIM",
        "maj": "Décembre 2025"
    }

@router.get("/private-placement-features")
async def private_placement_features():
    """Meilleures fonctionnalités cabinets placement privés intégrées"""
    return {
        "fonctionnalites": [
            {
                "source": "Michael Page / PageGroup",
                "feature": "Talent Mapping",
                "description": "Cartographie des talents disponibles par secteur et compétence",
                "disponible": True
            },
            {
                "source": "Hays",
                "feature": "Salary Benchmark",
                "description": "Benchmark salaires temps réel par poste/secteur",
                "disponible": True
            },
            {
                "source": "Manpower Group",
                "feature": "Workforce Forecast",
                "description": "Prévision besoins RH 6-12 mois par secteur",
                "disponible": True
            },
            {
                "source": "Adecco",
                "feature": "Skills Supply/Demand",
                "description": "Analyse offre/demande compétences en temps réel",
                "disponible": True
            },
            {
                "source": "Robert Half",
                "feature": "Specialized Matching",
                "description": "Matching ultra-spécialisé finance/IT/juridique",
                "disponible": True
            },
            {
                "source": "LinkedIn Talent",
                "feature": "Network Insights",
                "description": "Analyse réseau professionnel candidats",
                "disponible": False,
                "note": "Nécessite API LinkedIn"
            },
            {
                "source": "France Travail (Pôle Emploi)",
                "feature": "ROME-CI Matching",
                "description": "Référentiel métiers adapté Côte d'Ivoire",
                "disponible": True
            },
            {
                "source": "ANPE-CI",
                "feature": "SPE Standards",
                "description": "Critères qualité Service Public Emploi",
                "disponible": True
            }
        ]
    }

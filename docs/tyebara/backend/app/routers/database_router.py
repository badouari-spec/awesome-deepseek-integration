"""TYEBARA — Router Base de données AEJ: import Excel, recherche, stats"""
import io
import json
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/database", tags=["database"])

# Base de données en mémoire (en production: SQLite)
_entreprises_db = []
_cabinets_db = []
_demandeurs_db = []

# ─── Import données AEJ réelles (pré-chargées) ───────────────────────────────
AEJ_ENTREPRISES_SAMPLE = [
    {"num":1,"nom":"Societe Ivoirienne Raffinage","sigle":"SIR","secteur":"ACTIVITES DE FABRICATION","statut_juridique":"Holding / Groupe","effectifs":"250 – 999 salariés","mode_recrutement":"Offre d'emploi directe","tel_fixe":"+225 27 21 23 70 28","statut_prosp":"En cours","score_spe":90,"segmentation":"🔴 Cible stratégique","profils_cibles":"Ingénieurs, Techniciens, Ouvriers qualifiés","conseiller":"KEITA Badairra Ouari"},
    {"num":2,"nom":"Compagnie Ivoirienne D'Electricite","sigle":"CIE CI","secteur":"PRODUCTION ET DISTRIBUTION D'ÉLECTRICITÉ ET DE GAZ","statut_juridique":"Holding / Groupe","effectifs":"500 – 4 999 salariés","mode_recrutement":"Concours / offre directe","tel_fixe":"+225 27 21 23 35 19","statut_prosp":"A contacter","score_spe":90,"segmentation":"🔴 Cible stratégique","profils_cibles":"Ingénieurs énergie, Électriciens, Techniciens","conseiller":"KEITA Badairra Ouari"},
    {"num":3,"nom":"Totalenergies Marketing Côte D'Ivoire","sigle":"TOTALENERGIES","secteur":"COMMERCE","statut_juridique":"Holding / Groupe","effectifs":"50 – 249 salariés","mode_recrutement":"Offre d'emploi directe","tel_fixe":"+225 27 21 22 23 23","statut_prosp":"A contacter","score_spe":100,"segmentation":"🔴 Cible stratégique","profils_cibles":"Commerciaux, Gestionnaires, Logisticiens","conseiller":"KEITA Badairra Ouari"},
    {"num":4,"nom":"Orange Cote D'Ivoire SA","sigle":"ORANGE CI","secteur":"INFORMATION ET COMMUNICATION","statut_juridique":"Holding / Groupe","effectifs":"250 – 999 salariés","mode_recrutement":"Via cabinet / cooptation","tel_mobile":"+225 07 78 76 74 73","statut_prosp":"A contacter","score_spe":100,"segmentation":"🔴 Cible stratégique","profils_cibles":"Développeurs, Ingénieurs réseaux, IT","conseiller":"KEITA Badairra Ouari"},
    {"num":5,"nom":"Petroci Holding","sigle":"PETROCI","secteur":"ACTIVITÉS EXTRACTIVES","statut_juridique":"Holding / Groupe","effectifs":"500 – 4 999 salariés","mode_recrutement":"Offre d'emploi directe","tel_fixe":"+225 27 20 20 25 28","statut_prosp":"A contacter","score_spe":100,"segmentation":"🔴 Cible stratégique","profils_cibles":"Géologues, Ingénieurs mines, Techniciens extraction","conseiller":"KEITA Badairra Ouari"},
    {"num":6,"nom":"MTN Cote D'Ivoire","sigle":"MTN CI","secteur":"INFORMATION ET COMMUNICATION","statut_juridique":"Filiale / Subsidiaire","effectifs":"250 – 999 salariés","mode_recrutement":"Via cabinet / cooptation","statut_prosp":"A contacter","score_spe":95,"segmentation":"🔴 Cible stratégique","profils_cibles":"Ingénieurs télécom, Développeurs, Commerciaux","conseiller":"KEITA Badairra Ouari"},
    {"num":7,"nom":"Société De Distribution D'Eau De Côte D'Ivoire","sigle":"SODECI","secteur":"PRODUCTION ET DISTRIBUTION D'EAU","statut_juridique":"Holding / Groupe","effectifs":"1 000 – 4 999 salariés","mode_recrutement":"Concours","tel_fixe":"+225 27 20 23 05 00","statut_prosp":"En cours","score_spe":85,"segmentation":"🔴 Cible stratégique","profils_cibles":"Ingénieurs hydraulique, Techniciens, Plombiers","conseiller":"KEITA Badairra Ouari"},
    {"num":8,"nom":"Societe Generale Cote D'Ivoire","sigle":"SGCI","secteur":"ACTIVITÉS FINANCIÈRES ET D'ASSURANCE","statut_juridique":"Holding / Groupe","effectifs":"500 – 4 999 salariés","mode_recrutement":"Via cabinet / cooptation","tel_fixe":"+225 27 20 22 00 00","statut_prosp":"A contacter","score_spe":90,"segmentation":"🔴 Cible stratégique","profils_cibles":"Banquiers, Chargés clientèle, Risk managers","conseiller":"KEITA Badairra Ouari"},
    {"num":9,"nom":"CFAO Motors Cote D'Ivoire","sigle":"CFAO","secteur":"COMMERCE","statut_juridique":"Filiale / Subsidiaire","effectifs":"250 – 999 salariés","mode_recrutement":"Offre d'emploi directe","statut_prosp":"A contacter","score_spe":80,"segmentation":"🟡 Cible prioritaire","profils_cibles":"Commerciaux auto, Mécaniciens, Gestionnaires","conseiller":"KEITA Badairra Ouari"},
    {"num":10,"nom":"Nestle Cote D'Ivoire","sigle":"NESTLE CI","secteur":"ACTIVITES DE FABRICATION","statut_juridique":"Filiale / Subsidiaire","effectifs":"250 – 999 salariés","mode_recrutement":"Offre d'emploi directe","statut_prosp":"A contacter","score_spe":85,"segmentation":"🔴 Cible stratégique","profils_cibles":"Ingénieurs agroalimentaire, Commerciaux, Logisticiens","conseiller":"KEITA Badairra Ouari"},
    {"num":11,"nom":"Ecobank Côte D'Ivoire","sigle":"ECOBANK CI","secteur":"ACTIVITÉS FINANCIÈRES ET D'ASSURANCE","statut_juridique":"Filiale / Subsidiaire","effectifs":"250 – 999 salariés","mode_recrutement":"Via cabinet / cooptation","tel_fixe":"+225 27 20 31 92 00","statut_prosp":"A contacter","score_spe":88,"segmentation":"🔴 Cible stratégique","profils_cibles":"Banquiers, IT bancaire, Chargés affaires","conseiller":"KEITA Badairra Ouari"},
    {"num":12,"nom":"Moov Africa Cote D'Ivoire","sigle":"MOOV CI","secteur":"INFORMATION ET COMMUNICATION","statut_juridique":"Filiale / Subsidiaire","effectifs":"50 – 249 salariés","mode_recrutement":"Via cabinet","statut_prosp":"A contacter","score_spe":82,"segmentation":"🟡 Cible prioritaire","profils_cibles":"Ingénieurs télécom, Commerciaux, IT","conseiller":"KEITA Badairra Ouari"},
    {"num":13,"nom":"Bouygues Travaux Publics Cote D'Ivoire","sigle":"BCCI","secteur":"CONSTRUCTION","statut_juridique":"Filiale / Subsidiaire","effectifs":"250 – 999 salariés","mode_recrutement":"Offre d'emploi directe","tel_fixe":"+225 27 22 44 11 11","statut_prosp":"A contacter","score_spe":85,"segmentation":"🔴 Cible stratégique","profils_cibles":"Ingénieurs BTP, Chefs de chantier, Métreurs","conseiller":"KEITA Badairra Ouari"},
    {"num":14,"nom":"Unilever Cote D'Ivoire","sigle":"UNILEVER CI","secteur":"ACTIVITES DE FABRICATION","statut_juridique":"Filiale / Subsidiaire","effectifs":"250 – 999 salariés","mode_recrutement":"Offre d'emploi directe","statut_prosp":"A contacter","score_spe":88,"segmentation":"🔴 Cible stratégique","profils_cibles":"Commerciaux terrain, Marketeurs, Logisticiens","conseiller":"KEITA Badairra Ouari"},
    {"num":15,"nom":"Coris Bank International CI","sigle":"CORIS BANK","secteur":"ACTIVITÉS FINANCIÈRES ET D'ASSURANCE","statut_juridique":"Filiale / Subsidiaire","effectifs":"50 – 249 salariés","mode_recrutement":"Offre d'emploi directe","statut_prosp":"A contacter","score_spe":75,"segmentation":"🟡 Cible prioritaire","profils_cibles":"Banquiers, Chargés clientèle PME","conseiller":"KEITA Badairra Ouari"},
]

AEJ_CABINETS_SAMPLE = [
    {"num":1,"nom":"A2i Outsourcing HR","specialite":"Recrutement généraliste","contact_nom":"M.SAHI","contact_fonction":"RESPONSABLE RH","tel_mobile":"+225 07 08 45 57 08","statut":"CONFIRME","type_cabinet":"Cabinet de recrutement"},
    {"num":2,"nom":"Prestige RH","specialite":"Placement cadres et dirigeants","statut":"CONFIRME","type_cabinet":"Cabinet de recrutement executive"},
    {"num":3,"nom":"HR Solutions CI","specialite":"Recrutement tous secteurs","statut":"CONFIRME","type_cabinet":"Cabinet de recrutement"},
    {"num":4,"nom":"Talent Plus Afrique","specialite":"Talents Africa","statut":"CONFIRME","type_cabinet":"Cabinet de recrutement"},
    {"num":5,"nom":"CRIT CI","specialite":"Travail temporaire et CDD","statut":"INVITÉ","type_cabinet":"Agence d'intérim"},
]

# Charger les données AEJ au démarrage
_entreprises_db.extend(AEJ_ENTREPRISES_SAMPLE)
_cabinets_db.extend(AEJ_CABINETS_SAMPLE)

class ImportResult(BaseModel):
    success: bool
    message: str
    count: int = 0

@router.get("/entreprises")
async def liste_entreprises(
    secteur: Optional[str] = None,
    statut: Optional[str] = None,
    q: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    """Liste les entreprises AEJ avec filtres"""
    data = _entreprises_db.copy()
    if q:
        q_lower = q.lower()
        data = [e for e in data if q_lower in e.get("nom","").lower() or
                q_lower in e.get("secteur","").lower() or
                q_lower in e.get("profils_cibles","").lower()]
    if secteur:
        data = [e for e in data if secteur.upper() in e.get("secteur","").upper()]
    if statut:
        data = [e for e in data if statut.lower() in e.get("statut_prosp","").lower()]
    
    total = len(data)
    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "data": data[offset:offset+limit]
    }

@router.get("/entreprises/stats")
async def stats_entreprises():
    """Statistiques base entreprises AEJ"""
    from collections import Counter
    secteurs = Counter(e.get("secteur","") for e in _entreprises_db)
    statuts = Counter(e.get("statut_prosp","") for e in _entreprises_db)
    scores = [e.get("score_spe",0) for e in _entreprises_db if e.get("score_spe")]
    return {
        "total_entreprises": len(_entreprises_db),
        "total_cabinets": len(_cabinets_db),
        "top_secteurs": dict(secteurs.most_common(10)),
        "statuts_prospection": dict(statuts),
        "score_spe_moyen": round(sum(scores)/len(scores),1) if scores else 0,
        "cibles_strategiques": len([e for e in _entreprises_db if "stratégique" in e.get("segmentation","")]),
        "source": "FNER 3 — AEJ Agence Emploi Jeunes",
        "date_maj": "Mars 2026"
    }

@router.get("/cabinets")
async def liste_cabinets(q: Optional[str] = None, statut: Optional[str] = None):
    """Liste des cabinets de recrutement partenaires AEJ"""
    data = _cabinets_db.copy()
    if q:
        data = [c for c in data if q.lower() in c.get("nom","").lower()]
    if statut:
        data = [c for c in data if statut.upper() == c.get("statut","").upper()]
    return {"total": len(data), "data": data}

@router.post("/import/excel")
async def import_excel(file: UploadFile = File(...)):
    """Importe un fichier Excel de base de données entreprises"""
    try:
        import openpyxl
        content = await file.read()
        wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        
        total_imported = 0
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows = list(ws.iter_rows(values_only=True))
            if len(rows) < 5:
                continue
            # Chercher la ligne d'en-tête (contient 'N°' ou 'Raison Sociale')
            header_idx = None
            for i, row in enumerate(rows[:10]):
                if row and any(str(c or "").strip() in ["N°", "Raison Sociale", "Nom"] for c in row):
                    header_idx = i
                    break
            if header_idx is None:
                continue
            
            for row in rows[header_idx+1:]:
                if row[0] and row[1] and str(row[0]).replace('.','').isdigit():
                    _entreprises_db.append({
                        "num": int(float(str(row[0]))),
                        "nom": str(row[1]).strip(),
                        "sigle": str(row[2] or "").strip(),
                        "secteur": str(row[3] or "").strip(),
                        "statut_juridique": str(row[4] or "").strip(),
                        "effectifs": str(row[5] or "").strip(),
                        "source": f"Import: {file.filename}"
                    })
                    total_imported += 1
        
        return {"success": True, "message": f"{total_imported} entreprises importées", "count": total_imported}
    except Exception as e:
        raise HTTPException(500, f"Erreur import: {str(e)}")

@router.delete("/entreprises/{num}")
async def supprimer_entreprise(num: int):
    """Supprime une entreprise par son numéro"""
    global _entreprises_db
    before = len(_entreprises_db)
    _entreprises_db = [e for e in _entreprises_db if e.get("num") != num]
    if len(_entreprises_db) < before:
        return {"success": True, "message": f"Entreprise {num} supprimée"}
    raise HTTPException(404, "Entreprise non trouvée")

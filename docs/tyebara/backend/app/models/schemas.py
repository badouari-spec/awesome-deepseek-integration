"""TYEBARA — Schémas Pydantic"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


# ── Auth ─────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class UserCreate(BaseModel):
    email: str
    full_name: str
    password: str
    org_name: Optional[str] = None

class UserResponse(BaseModel):
    user_id: str
    email: str
    full_name: Optional[str]
    role: str
    org_id: Optional[str]
    class Config: from_attributes = True


# ── CVs ──────────────────────────────────────────────────────────
class CVResponse(BaseModel):
    cv_id: str
    candidate_id: Optional[str]
    filename: Optional[str]
    language: Optional[str]
    parsed_at: Optional[datetime]
    structured: Optional[Dict] = {}
    class Config: from_attributes = True


# ── Jobs ─────────────────────────────────────────────────────────
class JobCreate(BaseModel):
    title: str
    description: str
    required_skills: Optional[List[str]] = []
    location: Optional[str] = ""
    contract_type: Optional[str] = "CDI"
    experience_min: Optional[int] = 0
    education_level: Optional[str] = ""
    salary_range: Optional[str] = ""

class JobResponse(BaseModel):
    job_id: str
    title: str
    description: Optional[str]
    required_skills: Optional[List] = []
    location: Optional[str]
    contract_type: Optional[str]
    status: Optional[str]
    created_at: Optional[datetime]
    class Config: from_attributes = True


# ── Matching ─────────────────────────────────────────────────────
class MatchRequest(BaseModel):
    cv_ids: List[str]
    job_id: str
    priority: Optional[str] = "normal"

class MatchResponse(BaseModel):
    match_id: str
    cv_id: str
    job_id: str
    global_score: Optional[float] = 0
    competences_techniques: Optional[float] = 0
    experience_pertinente: Optional[float] = 0
    formation: Optional[float] = 0
    culture_fit: Optional[float] = 0
    potentiel_evolution: Optional[float] = 0
    communication_leadership: Optional[float] = 0
    recommendation: Optional[str]
    justification: Optional[str]
    points_forts: Optional[List] = []
    points_faibles: Optional[List] = []
    questions_entretien: Optional[List] = []
    plan_onboarding: Optional[List] = []
    pipeline_status: Optional[str] = "nouveau"
    notes: Optional[str] = ""
    status: Optional[str]
    created_at: Optional[datetime]
    cv_name: Optional[str] = ""
    job_title: Optional[str] = ""
    class Config: from_attributes = True

class PipelineUpdate(BaseModel):
    pipeline_status: str
    notes: Optional[str] = None

class PipelineStatusEnum:
    NOUVEAU   = "nouveau"
    EXAMEN    = "examen"
    ENTRETIEN = "entretien"
    OFFRE     = "offre"
    RECRUTE   = "recrute"
    REJETE    = "rejete"


# ── Stats ────────────────────────────────────────────────────────
class StatsResponse(BaseModel):
    nb_cvs: int
    nb_jobs: int
    nb_matches: int
    nb_top: int
    nb_pending: int
    pipeline: Dict[str, int]
    score_distribution: Dict[str, int]
    recent_matches: List[Dict]
    top_skills: List[Dict]


# ── Career Passport ──────────────────────────────────────────────
class PassportResponse(BaseModel):
    passport_id: str
    candidate_id: str
    career_score: float
    skills_map: Dict
    strengths: List
    gaps: List
    recommendations: List
    public_link: Optional[str]
    class Config: from_attributes = True


# ── Skill ────────────────────────────────────────────────────────
class SkillResponse(BaseModel):
    skill_id: str
    name: str
    category: str
    demand_score: float
    synonyms: List
    class Config: from_attributes = True


# ── LMI ─────────────────────────────────────────────────────────
class LMIResponse(BaseModel):
    country: str
    sector: str
    role: str
    avg_salary: Optional[float]
    demand_score: Optional[float]
    top_skills: List
    class Config: from_attributes = True

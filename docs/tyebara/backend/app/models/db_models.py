"""TYEBARA — Modèles SQLAlchemy (ORM)"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Float, Text, DateTime, ForeignKey,
    JSON, Boolean, Integer, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from ..database import Base

def new_uuid():
    return str(uuid.uuid4())


class Organization(Base):
    __tablename__ = "organizations"
    org_id      = Column(String(36), primary_key=True, default=new_uuid)
    name        = Column(String(200), nullable=False)
    plan        = Column(String(50), default="starter")  # starter, pro, business, enterprise
    country     = Column(String(10), default="CI")
    language    = Column(String(10), default="fr")
    settings    = Column(JSON, default=dict)
    created_at  = Column(DateTime, default=datetime.utcnow)

    users       = relationship("User", back_populates="org", cascade="all, delete-orphan")
    jobs        = relationship("Job", back_populates="org", cascade="all, delete-orphan")
    cvs         = relationship("CV", back_populates="org", cascade="all, delete-orphan")


class User(Base):
    __tablename__ = "users"
    user_id     = Column(String(36), primary_key=True, default=new_uuid)
    org_id      = Column(String(36), ForeignKey("organizations.org_id"), nullable=True)
    email       = Column(String(200), unique=True, nullable=False)
    full_name   = Column(String(200))
    role        = Column(String(50), default="recruiter")  # admin, recruiter, hr, viewer
    hashed_pw   = Column(String(200))
    is_active   = Column(Boolean, default=True)
    created_at  = Column(DateTime, default=datetime.utcnow)

    org         = relationship("Organization", back_populates="users")


class Candidate(Base):
    __tablename__ = "candidates"
    candidate_id = Column(String(36), primary_key=True, default=new_uuid)
    org_id       = Column(String(36), ForeignKey("organizations.org_id"), nullable=True)
    name         = Column(String(200))
    email        = Column(String(200))
    phone        = Column(String(50))
    location     = Column(String(200))
    career_score = Column(Float, default=0.0)
    passport_data= Column(JSON, default=dict)  # Digital Career Passport
    created_at   = Column(DateTime, default=datetime.utcnow)

    cvs          = relationship("CV", back_populates="candidate", cascade="all, delete-orphan")


class CV(Base):
    __tablename__ = "cvs"
    cv_id        = Column(String(36), primary_key=True, default=new_uuid)
    candidate_id = Column(String(36), ForeignKey("candidates.candidate_id"), nullable=True)
    org_id       = Column(String(36), ForeignKey("organizations.org_id"), nullable=True)
    filename     = Column(String(500))
    file_path    = Column(String(1000))
    raw_text     = Column(Text)
    structured   = Column(JSON, default=dict)  # {name, email, skills[], experience[], education[], languages[]}
    language     = Column(String(10), default="fr")
    parsed_at    = Column(DateTime, default=datetime.utcnow)

    candidate    = relationship("Candidate", back_populates="cvs")
    org          = relationship("Organization", back_populates="cvs")
    matches      = relationship("Match", back_populates="cv", cascade="all, delete-orphan")


class Job(Base):
    __tablename__ = "jobs"
    job_id          = Column(String(36), primary_key=True, default=new_uuid)
    org_id          = Column(String(36), ForeignKey("organizations.org_id"), nullable=True)
    title           = Column(String(300), nullable=False)
    description     = Column(Text)
    required_skills = Column(JSON, default=list)
    location        = Column(String(200))
    contract_type   = Column(String(50), default="CDI")  # CDI, CDD, Stage, Freelance
    experience_min  = Column(Integer, default=0)
    education_level = Column(String(100))
    salary_range    = Column(String(100))
    status          = Column(String(20), default="active")  # active, closed, draft
    created_at      = Column(DateTime, default=datetime.utcnow)

    org             = relationship("Organization", back_populates="jobs")
    matches         = relationship("Match", back_populates="job", cascade="all, delete-orphan")


class Match(Base):
    __tablename__ = "matches"
    match_id               = Column(String(36), primary_key=True, default=new_uuid)
    cv_id                  = Column(String(36), ForeignKey("cvs.cv_id"), nullable=False)
    job_id                 = Column(String(36), ForeignKey("jobs.job_id"), nullable=False)

    # Score global et 6 dimensions (0-100)
    global_score           = Column(Float, default=0.0)
    competences_techniques = Column(Float, default=0.0)
    experience_pertinente  = Column(Float, default=0.0)
    formation              = Column(Float, default=0.0)
    culture_fit            = Column(Float, default=0.0)
    potentiel_evolution    = Column(Float, default=0.0)
    communication_leadership = Column(Float, default=0.0)

    recommendation         = Column(String(50))   # TOP_MATCH, BON_MATCH, MATCH_PARTIEL, NON_RECOMMANDE
    justification          = Column(Text)
    points_forts           = Column(JSON, default=list)
    points_faibles         = Column(JSON, default=list)
    questions_entretien    = Column(JSON, default=list)
    plan_onboarding        = Column(JSON, default=list)
    full_report            = Column(JSON, default=dict)

    # Pipeline ATS
    pipeline_status        = Column(String(50), default="nouveau")
    # nouveau | examen | entretien | offre | recrute | rejete
    notes                  = Column(Text, default="")
    priority               = Column(String(20), default="normal")  # high, normal, low

    status                 = Column(String(20), default="pending")  # pending, completed, error
    error_message          = Column(Text)
    # Feedback recruteur (apprentissage)
    recruiter_rating       = Column(Integer)        # 1-5 étoiles
    recruiter_comment      = Column(Text, default="")
    created_at             = Column(DateTime, default=datetime.utcnow)
    updated_at             = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cv                     = relationship("CV", back_populates="matches")
    job                    = relationship("Job", back_populates="matches")
    interviews             = relationship("Interview", back_populates="match", cascade="all, delete-orphan")


class Interview(Base):
    __tablename__ = "interviews"
    interview_id  = Column(String(36), primary_key=True, default=new_uuid)
    match_id      = Column(String(36), ForeignKey("matches.match_id"), nullable=False)
    scheduled_at  = Column(DateTime)
    interview_type= Column(String(50), default="video")  # video, phone, onsite
    interviewer   = Column(String(200))
    notes         = Column(Text, default="")
    outcome       = Column(String(50))  # passed, failed, pending
    created_at    = Column(DateTime, default=datetime.utcnow)

    match         = relationship("Match", back_populates="interviews")


class Skill(Base):
    __tablename__ = "skills"
    skill_id     = Column(String(36), primary_key=True, default=new_uuid)
    name         = Column(String(200), nullable=False, unique=True)
    esco_uri     = Column(String(500))
    category     = Column(String(50), default="HARD_SKILL")  # HARD_SKILL, SOFT_SKILL, LANGUAGE, TOOL
    sector       = Column(JSON, default=list)
    synonyms     = Column(JSON, default=list)
    demand_score = Column(Float, default=50.0)
    created_at   = Column(DateTime, default=datetime.utcnow)


class SkillRelation(Base):
    __tablename__ = "skill_relations"
    id            = Column(Integer, primary_key=True, autoincrement=True)
    skill_id_a    = Column(String(36), ForeignKey("skills.skill_id"), nullable=False)
    skill_id_b    = Column(String(36), ForeignKey("skills.skill_id"), nullable=False)
    relation_type = Column(String(50))  # REQUIRES, ENHANCES, SIMILAR_TO, IS_PART_OF, LEADS_TO
    weight        = Column(Float, default=1.0)


class CareerPassport(Base):
    __tablename__ = "career_passports"
    passport_id  = Column(String(36), primary_key=True, default=new_uuid)
    candidate_id = Column(String(36), ForeignKey("candidates.candidate_id"), nullable=False)
    career_score = Column(Float, default=0.0)
    skills_map   = Column(JSON, default=dict)   # {skill: level} 0-100
    career_path  = Column(JSON, default=list)   # Historique postes
    strengths    = Column(JSON, default=list)
    gaps         = Column(JSON, default=list)
    recommendations = Column(JSON, default=list)
    public_link  = Column(String(200))          # Lien public du passeport
    qr_code      = Column(Text)                 # QR code base64
    updated_at   = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LMISnapshot(Base):
    """Labour Market Intelligence — snapshots marché du travail"""
    __tablename__ = "lmi_snapshots"
    snap_id      = Column(String(36), primary_key=True, default=new_uuid)
    country      = Column(String(10), default="CI")
    sector       = Column(String(200))
    role         = Column(String(200))
    avg_salary   = Column(Float)
    demand_score = Column(Float)  # 0-100 demande du marché
    supply_score = Column(Float)  # 0-100 offre de talents
    top_skills   = Column(JSON, default=list)
    snapshot_date= Column(DateTime, default=datetime.utcnow)


class Feedback(Base):
    """Feedback recruteur sur un match — alimente l'apprentissage de TYEBARA"""
    __tablename__ = "feedbacks"
    feedback_id  = Column(Integer, primary_key=True, autoincrement=True)
    match_id     = Column(String(36), ForeignKey("matches.match_id"), nullable=False)
    rating       = Column(Integer, nullable=False)  # 1-5 étoiles
    comment      = Column(Text, default="")
    created_at   = Column(DateTime, default=datetime.utcnow)

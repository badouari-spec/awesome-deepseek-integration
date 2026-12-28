"""TYEBARA — Configuration centrale v4"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

IS_FROZEN = getattr(sys, "frozen", False)
BASE_DIR = Path(sys.executable).parent if IS_FROZEN else Path(__file__).parent.parent.parent

load_dotenv(BASE_DIR / ".env")

# ── Base de données ──────────────────────────────────────────────
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite+aiosqlite:///{BASE_DIR / 'tyebara.db'}"
)

# ── LLM — Multi-provider avec Claude en priorité ────────────────
LLM_PROVIDER      = os.getenv("LLM_PROVIDER", "claude")
LLM_MODEL         = os.getenv("LLM_MODEL", "claude-sonnet-4-6")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OLLAMA_URL        = os.getenv("OLLAMA_URL", "http://localhost:11434")
GROQ_API_KEY      = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY", "")
DEEPSEEK_KEY      = os.getenv("DEEPSEEK_API_KEY", "")

# ── Authentification ─────────────────────────────────────────────
SECRET_KEY    = os.getenv("SECRET_KEY", "tyebara-secret-change-in-prod-2026")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_H  = int(os.getenv("JWT_EXPIRE_HOURS", "24"))
DEMO_MODE     = os.getenv("DEMO_MODE", "true").lower() == "true"

# ── App ──────────────────────────────────────────────────────────
APP_NAME    = "TYEBARA"
APP_VERSION = "4.0.0"
APP_SLOGAN  = "Le travail de l'homme — Intelligence Talent pour l'Afrique"
PORT        = int(os.getenv("PORT", "8000"))
DEBUG       = os.getenv("DEBUG", "false").lower() == "true"

# ── Fichiers uploadés ────────────────────────────────────────────
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads")))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_FILE_MB = int(os.getenv("MAX_FILE_MB", "50"))

# ── Scoring ──────────────────────────────────────────────────────
SCORE_WEIGHTS = {
    "competences_techniques":  0.30,
    "experience_pertinente":   0.20,
    "formation":               0.15,
    "culture_fit":             0.15,
    "potentiel_evolution":     0.10,
    "communication_leadership":0.10,
}
SCORE_TOP_MATCH = 80
SCORE_BON_MATCH = 60
SCORE_PARTIEL   = 40

# ── Modèles LLM par provider ─────────────────────────────────────
PROVIDER_MODELS = {
    "claude":   ["claude-sonnet-4-6", "claude-opus-4-5", "claude-haiku-4-5"],
    "ollama":   ["llama3.2:3b", "llama3.1:8b", "gemma3:4b", "mistral:7b"],
    "groq":     ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
    "openai":   ["gpt-4o-mini", "gpt-4o"],
    "deepseek": ["deepseek-chat", "deepseek-reasoner"],
}

# ── Organisations internationales partenaires ────────────────────
ORGS_PARTENAIRES = [
    "UNHCR", "OIM", "BIT/ILO", "UNICEF", "PNUD", "ONU Femmes",
    "Croix-Rouge", "Médecins Sans Frontières", "IRC", "NRC",
    "Agence Emploi Jeunes CI", "FDFP", "ANPE",
]

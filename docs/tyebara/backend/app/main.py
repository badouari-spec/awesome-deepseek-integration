"""TYEBARA — Entry point FastAPI"""
import sys
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .config import APP_NAME, APP_VERSION, PORT, DEBUG
from .database import init_db

# Résolution du dossier frontend (mode normal ou EXE PyInstaller)
if getattr(sys, "frozen", False):
    FRONTEND_DIR = Path(sys._MEIPASS) / "frontend"
else:
    FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title=f"{APP_NAME} API",
    version=APP_VERSION,
    description="Plateforme d'Intelligence Talent — Le travail de l'homme",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────
from .routers.cv_router              import router as cv_router
from .routers.job_router             import router as job_router
from .routers.match_router           import router as match_router
from .routers.settings_router        import router as settings_router
from .routers.learning_router        import router as learning_router
from .routers.entreprise_router      import router as entreprise_router
from .routers.demandeur_router       import router as demandeur_router
from .routers.organisation_router    import router as organisation_router
from .routers.google_drive_router    import router as drive_router
from .routers.cv_enhancement_router  import router as cv_enhance_router
from .routers.agent_router           import router as agent_router
from .routers.intelligence_router    import router as intelligence_router
from .routers.ollama_router          import router as ollama_router
from .routers.database_router        import router as database_router

app.include_router(cv_router)
app.include_router(job_router)
app.include_router(match_router)
app.include_router(settings_router)
app.include_router(learning_router)
app.include_router(entreprise_router)
app.include_router(demandeur_router)
app.include_router(organisation_router)
app.include_router(drive_router)
app.include_router(cv_enhance_router)
app.include_router(agent_router)
app.include_router(intelligence_router)
app.include_router(ollama_router)
app.include_router(database_router)

# ── Frontend statique ─────────────────────────────────────────────
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_frontend():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    @app.get("/{path:path}", include_in_schema=False)
    async def serve_spa(path: str):
        fp = FRONTEND_DIR / path
        if fp.exists() and fp.is_file():
            return FileResponse(str(fp))
        return FileResponse(str(FRONTEND_DIR / "index.html"))

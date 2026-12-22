@echo off
chcp 65001 >nul
title TYEBARA — Intelligence Talent pour l'Afrique

echo.
echo  ████████╗██╗   ██╗███████╗██████╗  █████╗ ██████╗  █████╗
echo     ██╔══╝╚██╗ ██╔╝██╔════╝██╔══██╗██╔══██╗██╔══██╗██╔══██╗
echo     ██║    ╚████╔╝ █████╗  ██████╔╝███████║██████╔╝███████║
echo     ██║     ╚██╔╝  ██╔══╝  ██╔══██╗██╔══██║██╔══██╗██╔══██║
echo     ██║      ██║   ███████╗██████╔╝██║  ██║██║  ██║██║  ██║
echo     ╚═╝      ╚═╝   ╚══════╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝
echo.
echo  Intelligence Talent pour l'Afrique — Le travail de l'homme
echo  ============================================================
echo.

REM Vérification Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe. Telechargez Python 3.11+ depuis python.org
    pause
    exit /b 1
)

REM Installation des dépendances si nécessaire
if not exist "venv" (
    echo [1/3] Creation de l'environnement virtuel...
    python -m venv venv
)

echo [2/3] Activation de l'environnement...
call venv\Scripts\activate.bat

echo [3/3] Installation des dependances...
pip install -q -r requirements.txt

REM Vérification Ollama
echo.
echo [INFO] Verification d'Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo [AVERTISSEMENT] Ollama n'est pas detecte sur localhost:11434
    echo [INFO] Telechargez Ollama depuis: https://ollama.ai
    echo [INFO] Puis lancez: ollama pull llama3.2:3b
    echo.
)

REM Lancement TYEBARA
echo.
echo [LANCEMENT] TYEBARA demarre sur http://localhost:8000
echo [INFO] Appuyez sur Ctrl+C pour arreter
echo.

start "" "http://localhost:8000"
python run.py

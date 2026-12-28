@echo off
title TYEBARA -- Intelligence Talent pour l'Afrique

set TYEBARA_DIR=%~dp0

if not exist "%TYEBARA_DIR%venv\" (
    echo [!] TYEBARA n'est pas installe. Lancez d'abord INSTALL.bat
    pause
    exit /b 1
)

call "%TYEBARA_DIR%venv\Scripts\activate.bat"

REM Lancer Ollama si disponible
if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
    tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find /I "ollama.exe" >nul
    if errorlevel 1 (
        start "" /B "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" serve >nul 2>&1
        timeout /t 2 /nobreak >nul
    )
)

REM Ouvrir le navigateur
timeout /t 2 /nobreak >nul
start "" "http://localhost:8000"

REM Lancer TYEBARA
cd /d "%TYEBARA_DIR%"
python run.py

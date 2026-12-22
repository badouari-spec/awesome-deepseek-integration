@echo off
chcp 65001 >nul
title TYEBARA — Installation automatique

echo.
echo  ╔═══════════════════════════════════════════════════════════╗
echo  ║          TYEBARA — INSTALLATION AUTOMATIQUE               ║
echo  ║      Intelligence Talent pour l'Afrique v1.0              ║
echo  ╚═══════════════════════════════════════════════════════════╝
echo.
echo  Cet installeur va configurer TYEBARA sur votre PC Windows
echo.

REM ── Python ───────────────────────────────────────────────────────
echo [ETAPE 1/5] Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python non detecte. Telechargement en cours...
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.7/python-3.12.7-amd64.exe' -OutFile 'python_installer.exe'"
    echo [!] Lancez python_installer.exe puis relancez INSTALLER.bat
    echo     Cochez BIEN "Add Python to PATH" pendant l'installation !
    start python_installer.exe
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do echo     ✓ %%i detecte

REM ── Virtualenv ──────────────────────────────────────────────────
echo.
echo [ETAPE 2/5] Creation de l'environnement virtuel...
if exist venv (
    echo     ✓ Environnement existant detecte
) else (
    python -m venv venv
    echo     ✓ Environnement cree
)
call venv\Scripts\activate.bat

REM ── Pip upgrade ─────────────────────────────────────────────────
echo.
echo [ETAPE 3/5] Mise a jour des outils...
python -m pip install --upgrade pip setuptools wheel -q
echo     ✓ pip mis a jour

REM ── Dependances ─────────────────────────────────────────────────
echo.
echo [ETAPE 4/5] Installation des dependances Python...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [ERREUR] Echec installation dependances
    pause
    exit /b 1
)
echo     ✓ Toutes les dependances installees

REM ── Ollama ──────────────────────────────────────────────────────
echo.
echo [ETAPE 5/5] Verification d'Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo.
    echo  ╔═══════════════════════════════════════════════════════════╗
    echo  ║               OLLAMA REQUIS                               ║
    echo  ║                                                           ║
    echo  ║  1. Telechargez Ollama : https://ollama.ai                ║
    echo  ║  2. Installez et lancez Ollama                            ║
    echo  ║  3. Ouvrez un terminal et tapez :                         ║
    echo  ║     ollama pull llama3.2:3b                               ║
    echo  ║  4. Relancez start.bat                                    ║
    echo  ╚═══════════════════════════════════════════════════════════╝
    echo.
    set /p OPEN_OLLAMA="Ouvrir le site Ollama maintenant ? (O/N): "
    if /i "%OPEN_OLLAMA%"=="O" start "" "https://ollama.ai"
) else (
    echo     ✓ Ollama detecte et actif
    echo.
    echo     Telechargement du modele LLaMA 3.2 (3B)...
    ollama pull llama3.2:3b
)

REM ── Raccourci bureau ────────────────────────────────────────────
echo.
echo [BONUS] Creation du raccourci bureau...
set SHORTCUT_PATH=%USERPROFILE%\Desktop\TYEBARA.lnk
set SCRIPT_DIR=%~dp0
powershell -Command ^
  "$WshShell = New-Object -comObject WScript.Shell; ^
   $Shortcut = $WshShell.CreateShortcut('%SHORTCUT_PATH%'); ^
   $Shortcut.TargetPath = '%SCRIPT_DIR%start.bat'; ^
   $Shortcut.WorkingDirectory = '%SCRIPT_DIR%'; ^
   $Shortcut.Description = 'TYEBARA - Intelligence Talent'; ^
   $Shortcut.Save()" 2>nul
echo     ✓ Raccourci cree sur le bureau

REM ── Fin ─────────────────────────────────────────────────────────
echo.
echo  ╔═══════════════════════════════════════════════════════════╗
echo  ║           INSTALLATION TERMINEE !                        ║
echo  ║                                                           ║
echo  ║  Lancez TYEBARA avec : start.bat                         ║
echo  ║  Ou double-cliquez sur l'icone TYEBARA sur votre bureau  ║
echo  ║                                                           ║
echo  ║  Interface : http://localhost:8000                        ║
echo  ╚═══════════════════════════════════════════════════════════╝
echo.
set /p LAUNCH_NOW="Lancer TYEBARA maintenant ? (O/N): "
if /i "%LAUNCH_NOW%"=="O" (
    call start.bat
)
pause

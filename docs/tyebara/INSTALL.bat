@echo off
chcp 65001 >nul
title TYEBARA — Installation Automatique Complète

cls
echo.
echo  ████████╗██╗   ██╗███████╗██████╗  █████╗ ██████╗  █████╗
echo     ██╔══╝╚██╗ ██╔╝██╔════╝██╔══██╗██╔══██╗██╔══██╗██╔══██╗
echo     ██║    ╚████╔╝ █████╗  ██████╔╝███████║██████╔╝███████║
echo     ██║     ╚██╔╝  ██╔══╝  ██╔══██╗██╔══██║██╔══██╗██╔══██║
echo     ██║      ██║   ███████╗██████╔╝██║  ██║██║  ██║██║  ██║
echo     ╚═╝      ╚═╝   ╚══════╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝
echo.
echo  Intelligence Talent pour l'Afrique — 100%% Local ^& Gratuit
echo  ============================================================
echo  Aucun compte — Aucune clé API — Aucune limite
echo  Vos données restent sur votre PC
echo  ============================================================
echo.
echo  Appuyez sur une touche pour démarrer l'installation...
pause >nul

REM ════════════════════════════════════════════════════════
REM ETAPE 0 — Variables
REM ════════════════════════════════════════════════════════
set TYEBARA_DIR=%~dp0
set PYTHON_MIN=3.11
set OLLAMA_EXE=OllamaSetup.exe
set OLLAMA_URL=https://github.com/ollama/ollama/releases/latest/download/OllamaSetup.exe
set LLM_MODEL=llama3.2:3b

echo [0/6] Verification du systeme...

REM ════════════════════════════════════════════════════════
REM ETAPE 1 — Python
REM ════════════════════════════════════════════════════════
echo.
echo [1/6] Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python non detecte. Telechargement de Python 3.12...
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.7/python-3.12.7-amd64.exe' -OutFile '%TEMP%\python_setup.exe' -UseBasicParsing"
    echo [!] Lancement de l'installeur Python...
    echo     IMPORTANT: Cochez "Add Python to PATH" !
    start /wait "%TEMP%\python_setup.exe" /quiet InstallAllUsers=1 PrependPath=1
    python --version >nul 2>&1
    if errorlevel 1 (
        echo [ERREUR] Python n'a pas pu etre installe.
        echo Telechargez Python manuellement sur: https://python.org
        pause
        exit /b 1
    )
)
for /f "tokens=*" %%i in ('python --version') do echo     [OK] %%i

REM ════════════════════════════════════════════════════════
REM ETAPE 2 — Environnement virtuel
REM ════════════════════════════════════════════════════════
echo.
echo [2/6] Creation de l'environnement Python...
if exist "%TYEBARA_DIR%venv\" (
    echo     [OK] Environnement existant detecte
) else (
    python -m venv "%TYEBARA_DIR%venv"
    echo     [OK] Environnement cree
)
call "%TYEBARA_DIR%venv\Scripts\activate.bat"
python -m pip install --upgrade pip setuptools wheel -q
echo     [OK] pip mis a jour

REM ════════════════════════════════════════════════════════
REM ETAPE 3 — Dependances Python
REM ════════════════════════════════════════════════════════
echo.
echo [3/6] Installation des dependances Python...
pip install -r "%TYEBARA_DIR%requirements.txt" -q --no-warn-script-location
if errorlevel 1 (
    echo [ERREUR] Echec installation dependances
    echo Verifiez votre connexion internet et relancez INSTALL.bat
    pause
    exit /b 1
)
echo     [OK] Toutes les dependances installees

REM ════════════════════════════════════════════════════════
REM ETAPE 4 — Fichier de configuration
REM ════════════════════════════════════════════════════════
echo.
echo [4/6] Configuration de TYEBARA...
if not exist "%TYEBARA_DIR%.env" (
    (
        echo # TYEBARA — Configuration locale
        echo LLM_PROVIDER=ollama
        echo LLM_MODEL=llama3.2:3b
        echo OLLAMA_URL=http://localhost:11434
        echo DATABASE_URL=sqlite+aiosqlite:///./tyebara.db
        echo SECRET_KEY=tyebara-local-key-auto-generated
        echo DEMO_MODE=true
        echo PORT=8000
        echo MAX_FILE_MB=50
    ) > "%TYEBARA_DIR%.env"
    echo     [OK] Configuration creee ^(mode demo, sans authentification^)
) else (
    echo     [OK] Configuration existante conservee
)

REM ════════════════════════════════════════════════════════
REM ETAPE 5 — Ollama (LLM local)
REM ════════════════════════════════════════════════════════
echo.
echo [5/6] Installation d'Ollama ^(IA locale^)...

REM Vérifier si Ollama est déjà installé
ollama --version >nul 2>&1
if not errorlevel 1 (
    echo     [OK] Ollama deja installe
    goto :pull_model
)

REM Vérifier si déjà installé dans Program Files
if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
    echo     [OK] Ollama trouve dans %LOCALAPPDATA%\Programs\Ollama\
    set PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama
    goto :pull_model
)

REM Télécharger et installer Ollama
echo     Telechargement d'Ollama ^(~500 MB^)...
powershell -Command "Invoke-WebRequest -Uri '%OLLAMA_URL%' -OutFile '%TEMP%\%OLLAMA_EXE%' -UseBasicParsing"
if errorlevel 1 (
    echo     [AVERTISSEMENT] Telechargement echoue. Installation manuelle requise.
    echo     Visitez: https://ollama.ai
    goto :skip_ollama
)
echo     Installation d'Ollama en cours...
start /wait "%TEMP%\%OLLAMA_EXE%" /S
set PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama
echo     [OK] Ollama installe

:pull_model
REM Lancer Ollama en arrière-plan
start "" /B "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" serve >nul 2>&1
timeout /t 3 /nobreak >nul

REM Télécharger le modèle LLaMA 3.2
echo     Telechargement du modele %LLM_MODEL%...
echo     ^(Premiere installation: ~2 GB — a faire une seule fois^)
ollama pull %LLM_MODEL%
if errorlevel 1 (
    echo     [AVERTISSEMENT] Modele non telecharge. Telechargez-le plus tard:
    echo     ollama pull %LLM_MODEL%
) else (
    echo     [OK] Modele %LLM_MODEL% pret
)
goto :done_ollama

:skip_ollama
echo     [!] Ollama non installe. TYEBARA fonctionnera sans IA locale.
echo     Telechargez Ollama manuellement: https://ollama.ai
echo     Puis: ollama pull llama3.2:3b

:done_ollama

REM ════════════════════════════════════════════════════════
REM ETAPE 6 — Raccourci bureau
REM ════════════════════════════════════════════════════════
echo.
echo [6/6] Creation du raccourci bureau...
set SHORTCUT_PATH=%USERPROFILE%\Desktop\TYEBARA.lnk
powershell -Command ^
  "$WshShell = New-Object -comObject WScript.Shell; ^
   $Shortcut = $WshShell.CreateShortcut('%SHORTCUT_PATH%'); ^
   $Shortcut.TargetPath = '%TYEBARA_DIR%LANCER_TYEBARA.bat'; ^
   $Shortcut.WorkingDirectory = '%TYEBARA_DIR%'; ^
   $Shortcut.Description = 'TYEBARA - Intelligence Talent pour l Afrique'; ^
   $Shortcut.Save()" 2>nul
echo     [OK] Raccourci cree sur le bureau

REM ════════════════════════════════════════════════════════
REM RÉSUMÉ
REM ════════════════════════════════════════════════════════
echo.
echo  ╔═══════════════════════════════════════════════════════════╗
echo  ║          INSTALLATION TERMINEE !                         ║
echo  ║                                                           ║
echo  ║  TYEBARA est pret. Lancez-le avec :                      ║
echo  ║                                                           ║
echo  ║  1. L'icone TYEBARA sur votre bureau                     ║
echo  ║  2. LANCER_TYEBARA.bat dans ce dossier                   ║
echo  ║                                                           ║
echo  ║  Interface : http://localhost:8000                        ║
echo  ║                                                           ║
echo  ║  Sans identifiant — Sans limite — 100%% local            ║
echo  ╚═══════════════════════════════════════════════════════════╝
echo.
set /p LAUNCH="Lancer TYEBARA maintenant ? (O/N): "
if /i "%LAUNCH%"=="O" (
    call "%TYEBARA_DIR%LANCER_TYEBARA.bat"
)
pause

@echo off
title TYEBARA -- Installation Automatique Complete

cls
echo.
echo  TYEBARA -- Intelligence Talent pour l'Afrique
echo  ============================================================
echo  Aucun compte -- Aucune cle API -- Aucune limite
echo  Vos donnees restent sur votre PC
echo  ============================================================
echo.
echo  Appuyez sur une touche pour demarrer l'installation...
pause >nul

set TYEBARA_DIR=%~dp0
set OLLAMA_URL=https://github.com/ollama/ollama/releases/latest/download/OllamaSetup.exe
set LLM_MODEL=llama3.2:3b

echo [1/6] Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python non detecte. Telechargement de Python 3.12...
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.7/python-3.12.7-amd64.exe' -OutFile '%TEMP%\python_setup.exe' -UseBasicParsing"
    start /wait "%TEMP%\python_setup.exe" /quiet InstallAllUsers=1 PrependPath=1
    python --version >nul 2>&1
    if errorlevel 1 (
        echo [ERREUR] Python n'a pas pu etre installe.
        pause
        exit /b 1
    )
)
for /f "tokens=*" %%i in ('python --version') do echo     [OK] %%i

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

echo [3/6] Installation des dependances Python...
pip install -r "%TYEBARA_DIR%requirements.txt" -q --no-warn-script-location
if errorlevel 1 (
    echo [ERREUR] Echec installation dependances
    pause
    exit /b 1
)
echo     [OK] Toutes les dependances installees

echo [4/6] Configuration de TYEBARA...
if not exist "%TYEBARA_DIR%.env" (
    (
        echo LLM_PROVIDER=ollama
        echo LLM_MODEL=llama3.2:3b
        echo OLLAMA_URL=http://localhost:11434
        echo DATABASE_URL=sqlite+aiosqlite:///./tyebara.db
        echo SECRET_KEY=tyebara-local-key
        echo DEMO_MODE=true
        echo PORT=8000
        echo MAX_FILE_MB=50
    ) > "%TYEBARA_DIR%.env"
    echo     [OK] Configuration creee
) else (
    echo     [OK] Configuration existante conservee
)

echo [5/6] Installation d'Ollama (IA locale)...
where ollama >nul 2>&1
if not errorlevel 1 (
    echo     [OK] Ollama deja installe
    goto pull_model
)
if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
    echo     [OK] Ollama trouve
    set PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama
    goto pull_model
)
echo     Telechargement d'Ollama (~500 MB)...
powershell -Command "Invoke-WebRequest -Uri '%OLLAMA_URL%' -OutFile '%TEMP%\OllamaSetup.exe' -UseBasicParsing"
if errorlevel 1 (
    echo     [!] Telechargement Ollama echoue. Visitez: https://ollama.ai
    goto skip_ollama
)
start /wait "%TEMP%\OllamaSetup.exe" /S
set PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama
echo     [OK] Ollama installe

:pull_model
start "" /B "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" serve >nul 2>&1
timeout /t 3 /nobreak >nul
echo     Telechargement du modele %LLM_MODEL% (~2 GB -- une seule fois)...
ollama pull %LLM_MODEL%
echo     [OK] Modele pret
goto done_ollama

:skip_ollama
echo     [!] Ollama non installe. TYEBARA fonctionnera sans IA locale.

:done_ollama
echo [6/6] Creation du raccourci bureau...
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\TYEBARA.lnk'); $Shortcut.TargetPath = '%TYEBARA_DIR%LANCER_TYEBARA.bat'; $Shortcut.WorkingDirectory = '%TYEBARA_DIR%'; $Shortcut.Description = 'TYEBARA - Intelligence Talent pour lAfrique'; $Shortcut.Save()" 2>nul
echo     [OK] Raccourci cree sur le bureau

echo.
echo  ============================================================
echo  INSTALLATION TERMINEE !
echo.
echo  Lancez TYEBARA avec :
echo  - L'icone TYEBARA sur votre bureau
echo  - LANCER_TYEBARA.bat dans ce dossier
echo.
echo  Interface : http://localhost:8000
echo  Sans identifiant -- Sans limite -- 100%% local
echo  ============================================================
echo.
set /p LAUNCH=Lancer TYEBARA maintenant ? (O/N): 
if /i "%LAUNCH%"=="O" (
    call "%TYEBARA_DIR%LANCER_TYEBARA.bat"
)
pause

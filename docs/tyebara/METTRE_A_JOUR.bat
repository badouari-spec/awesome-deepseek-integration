@echo off
title TYEBARA -- Mise a jour

echo.
echo  TYEBARA -- Mise a jour automatique
echo  ===================================
echo.

set TYEBARA_DIR=%~dp0
set GIT_REPO=https://github.com/badouari-spec/awesome-deepseek-integration
set GIT_BRANCH=claude/ai-cv-matching-software-ja5bny
set GIT_PATH=docs/tyebara

echo [1/3] Verification de git...
where git >nul 2>&1
if errorlevel 1 (
    echo [!] Git non installe. Telechargez : https://git-scm.com
    pause
    exit /b 1
)
echo     [OK] Git trouve

echo [2/3] Telechargement des mises a jour...
powershell -Command "Invoke-WebRequest -Uri '%GIT_REPO%/archive/%GIT_BRANCH%.zip' -OutFile '%TEMP%\tyebara_update.zip' -UseBasicParsing" 2>nul
if errorlevel 1 (
    echo [!] Telechargement echoue. Verifiez votre connexion internet.
    pause
    exit /b 1
)
echo     [OK] Archive telechargee

echo [3/3] Installation des mises a jour...
powershell -Command "Expand-Archive -Path '%TEMP%\tyebara_update.zip' -DestinationPath '%TEMP%\tyebara_upd' -Force"

REM Copier les fichiers du logiciel (pas les donnees)
for /d %%D in ("%TEMP%\tyebara_upd\*") do (
    xcopy "%%D\%GIT_PATH%\backend\*" "%TYEBARA_DIR%backend\" /E /Y /Q >nul 2>&1
    xcopy "%%D\%GIT_PATH%\frontend\*" "%TYEBARA_DIR%frontend\" /E /Y /Q >nul 2>&1
    copy "%%D\%GIT_PATH%\requirements.txt" "%TYEBARA_DIR%" >nul 2>&1
    copy "%%D\%GIT_PATH%\run.py" "%TYEBARA_DIR%" >nul 2>&1
)

REM Mettre a jour les dependances Python
call "%TYEBARA_DIR%venv\Scripts\activate.bat"
pip install -r "%TYEBARA_DIR%requirements.txt" -q --no-warn-script-location

echo.
echo  ===================================
echo  MISE A JOUR TERMINEE :)
echo  Relancez TYEBARA pour appliquer.
echo  ===================================
echo.
pause

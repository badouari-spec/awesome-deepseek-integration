@echo off
chcp 65001 >nul
title TYEBARA — Build EXE Windows

echo.
echo  ╔═══════════════════════════════════════════════════════╗
echo  ║   TYEBARA — CONSTRUCTION DE L'EXECUTABLE WINDOWS     ║
echo  ╚═══════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0..\.."

call venv\Scripts\activate.bat 2>nul || (
    echo [!] Lancez d'abord INSTALLER.bat
    pause
    exit /b 1
)

echo [1/3] Installation de PyInstaller...
pip install pyinstaller -q
echo     ✓ PyInstaller pret

echo.
echo [2/3] Construction de TYEBARA.exe...
pyinstaller ^
    --name "TYEBARA" ^
    --onedir ^
    --windowed ^
    --add-data "frontend;frontend" ^
    --hidden-import "aiosqlite" ^
    --hidden-import "pdfplumber" ^
    --hidden-import "docx" ^
    --hidden-import "openpyxl" ^
    --hidden-import "striprtf" ^
    --hidden-import "bs4" ^
    --hidden-import "sqlalchemy.dialects.sqlite" ^
    --collect-all "pdfplumber" ^
    run.py

if errorlevel 1 (
    echo [ERREUR] Echec de la construction
    pause
    exit /b 1
)

echo.
echo [3/3] Finalisation...
if exist "dist\TYEBARA\TYEBARA.exe" (
    echo     ✓ TYEBARA.exe cree dans dist\TYEBARA\
    echo.
    echo  ╔═══════════════════════════════════════════════════╗
    echo  ║   BUILD REUSSI !                                  ║
    echo  ║                                                   ║
    echo  ║   Executables dans : dist\TYEBARA\                ║
    echo  ║   Lancez : dist\TYEBARA\TYEBARA.exe               ║
    echo  ╚═══════════════════════════════════════════════════╝
    explorer dist\TYEBARA
) else (
    echo [!] TYEBARA.exe introuvable - verifiez les logs ci-dessus
)

pause

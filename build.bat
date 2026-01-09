@echo off
echo --- 📦 CONSTRUCTION DU PACKAGE WINDOWS (EXE) ---
echo.

REM 1. Activation de l'environnement virtuel
echo [1/3] Activation de l'environnement...
call .venv\Scripts\activate

REM 2. Installation de PyInstaller (si absent)
echo [2/3] Verification de PyInstaller...
uv pip install pyinstaller

REM 3. Construction de l'exécutable
echo [3/3] Generation de l'EXE en cours (patience)...
REM --noconsole : Cache la fenetre noire de terminal
REM --onefile : Tout dans un seul fichier .exe
REM --name : Nom du fichier final
REM --hidden-import : Aide PyInstaller a trouver les modules dynamiques
pyinstaller --noconsole --onefile --name "SecondBrain_Backend" --hidden-import=babel.numbers --clean main.py

echo.
echo -------------------------------------------------------
echo ✅ SUCCES ! Votre logiciel est pret.
echo 📂 Il se trouve dans le dossier : dist\SecondBrain_Backend.exe
echo.
echo ⚠️  IMPORTANT :
echo N'oubliez pas de copier votre fichier .env a cote de l'executable !
echo -------------------------------------------------------
pause
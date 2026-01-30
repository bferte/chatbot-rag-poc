@echo off
echo ================================================================
echo 🚀 Demarrage du Chatbot RAG POC
echo ================================================================
echo.

REM Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installe
    echo Installez Python depuis: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo ✅ Python detecte

REM Verifier Ollama
ollama --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Ollama n'est pas installe
    echo Telechargez-le depuis: https://ollama.ai
    pause
    exit /b 1
)
echo ✅ Ollama detecte

REM Verifier si Ollama est demarre
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Demarrage d'Ollama en arriere-plan...
    start /B ollama serve
    timeout /t 3 /nobreak >nul
)
echo ✅ Ollama est demarre

REM Verifier si le modele est telecharge
ollama list | findstr "llama3.2" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Telechargement du modele llama3.2...
    echo    Cela peut prendre quelques minutes...
    ollama pull llama3.2
)
echo ✅ Modele llama3.2 disponible

REM Verifier LLaVA (optionnel)
ollama list | findstr "llava" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Modele LLaVA non installe (detection limitee)
    echo    Pour l'installer: ollama pull llava
) else (
    echo ✅ Modele LLaVA disponible
)

REM Installer les dependances Python si necessaire
if not exist "backend\venv" (
    echo 📦 Creation de l'environnement virtuel...
    cd backend
    python -m venv venv
    call venv\Scripts\activate
    echo    Installation des dependances...
    pip install -q -r requirements.txt
    if errorlevel 1 (
        echo ❌ Erreur lors de l'installation des dependances
        pause
        exit /b 1
    )
    echo ✅ Dependances installees
    cd ..
) else (
    echo ✅ Environnement virtuel existant
)

REM Verifier Tesseract (optionnel)
tesseract --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Tesseract non installe (OCR limite)
    echo    Pour l'installer: https://github.com/UB-Mannheim/tesseract/wiki
) else (
    echo ✅ Tesseract detecte (OCR active)
)

echo.
echo ================================================================
echo 🚀 Demarrage du backend...
echo ================================================================
echo.

REM Demarrer le backend
cd backend
call venv\Scripts\activate
start /B python app.py
cd ..

REM Attendre que le backend soit pret
echo ⏳ Attente du backend (15 secondes)...
timeout /t 15 /nobreak >nul

REM Verifier que le backend est demarre
curl -s http://localhost:8000 >nul 2>&1
if errorlevel 1 (
    echo ❌ Erreur: Le backend n'a pas demarre
    echo    Verifiez Python et les dependances
    pause
    exit /b 1
)
echo ✅ Backend demarre sur http://localhost:8000

REM Ouvrir le frontend
echo.
echo 🌐 Ouverture du frontend...
start frontend\index.html

echo.
echo ================================================================
echo ✅ Application demarree avec succes!
echo ================================================================
echo.
echo 📊 URLs importantes:
echo    • Chat:        frontend\index.html
echo    • Back-office: frontend\admin.html  
echo    • API:         http://localhost:8000
echo    • Ollama:      http://localhost:11434
echo.
echo 🚀 Premiers pas:
echo    1. Cliquez sur 'Charger donnees d'exemple'
echo    2. Posez une question: 'Qui est le CEO de TechInnovate?'
echo    3. Explorez le back-office (⚙️)
echo.
echo 📖 Documentation:
echo    • INSTALL.md - Guide d'installation
echo    • QUICKSTART.md - Demarrage rapide
echo    • BACKOFFICE_GUIDE.md - Guide du back-office
echo.
echo 🛑 Pour arreter: Fermez cette fenetre
echo.
echo ================================================================
echo.
pause

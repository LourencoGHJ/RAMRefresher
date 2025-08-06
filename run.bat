@echo off
echo 🚀 Iniciando RAMRefresher...
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado! Por favor, instale Python 3.8 ou superior.
    pause
    exit /b 1
)

REM Verificar se está executando como administrador
net session >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Aviso: Não está executando como administrador.
    echo    Algumas funcionalidades podem ser limitadas.
    echo.
)

REM Instalar dependências se necessário
if not exist "venv" (
    echo 📦 Criando ambiente virtual...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo 📥 Instalando dependências...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

REM Executar aplicativo
echo ✅ Iniciando RAMRefresher...
python main.py

if errorlevel 1 (
    echo.
    echo ❌ Erro ao executar RAMRefresher
    pause
)

deactivate
@echo off
REM Quick start script for MediFlow AI backend (Windows)

echo.
echo 🏥 MediFlow AI - Backend Setup
echo ==============================

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python version: %PYTHON_VERSION%

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo ✓ Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo 📦 Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

REM Create .env if it doesn't exist
if not exist ".env" (
    echo ⚙️  Creating .env from template...
    copy .env.example .env
    echo 📝 Please edit .env with your configuration
)

REM Create uploads directory
if not exist "uploads" mkdir uploads

REM Run tests
echo 🧪 Running tests...
pytest app/tests/ -v

echo.
echo ✅ Setup complete!
echo.
echo 📝 Next steps:
echo 1. Edit .env with your LLM configuration
echo 2. Start the server: uvicorn app.main:app --reload
echo 3. Visit http://localhost:8000/docs for API documentation
echo.

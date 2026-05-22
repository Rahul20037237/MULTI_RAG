@echo off
REM RAG System Installer and Launcher for Windows

echo.
echo ================================================================
echo   RAG Document Management System - Installer
echo ================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed or not in PATH
    echo Please install Python 3.12+ from https://www.python.org
    pause
    exit /b 1
)

echo ✅ Python found
python --version
echo.

REM Check if .env exists
if not exist ".env" (
    echo ❌ ERROR: .env file not found!
    echo.
    echo Please create a .env file with:
    echo MODEL_NAME=llama-3.3-70b-versatile
    echo API=gsk_YOUR_GROQ_API_KEY
    echo TOken_size=512
    echo Supabase_api=sb_secret_YOUR_SUPABASE_KEY
    echo Supabase_url=postgresql://user:pass@host:port/postgres
    echo.
    pause
    exit /b 1
)

echo ✅ .env file found
echo.

REM Install/upgrade dependencies
echo Installing dependencies (this may take a few minutes)...
echo.
pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ✅ Dependencies installed successfully!
echo.
echo ================================================================
echo   Starting RAG Frontend
echo ================================================================
echo.
echo Opening http://localhost:7862 in your browser...
echo.
echo Press Ctrl+C to stop the server
echo.

python frontend.py

pause

@echo off
title Gaea eKYC System

echo 🛡️ Starting Gaea eKYC System...

REM Check if virtual environment exists
if not exist ".venv" (
    echo ❌ Virtual environment not found. Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Activate virtual environment
echo 📦 Activating virtual environment...
call .venv\Scripts\activate.bat

REM Check if requirements are installed
echo 🔍 Checking dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo 📥 Installing dependencies...
    pip install -r requirements.txt
)

REM Check environment variables
if not exist ".env" (
    echo ⚠️ No .env file found. Using defaults...
    echo 📝 Consider copying .env.example to .env and configuring your settings
)

REM Start the server
echo 🚀 Starting server...
uvicorn src.presentation.main:app --reload --host 127.0.0.1 --port 8000

echo ✅ Server started successfully!
echo 📖 API Documentation: http://127.0.0.1:8000/docs
echo 🔄 ReDoc: http://127.0.0.1:8000/redoc

pause

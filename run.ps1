#!/usr/bin/env pwsh
<#
    RAG System Installer and Launcher for Windows PowerShell
#>

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  RAG Document Management System - Installer" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "❌ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.12+ from https://www.python.org" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "❌ ERROR: .env file not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create a .env file with:" -ForegroundColor Yellow
    Write-Host "  MODEL_NAME=llama-3.3-70b-versatile" -ForegroundColor Yellow
    Write-Host "  API=gsk_YOUR_GROQ_API_KEY" -ForegroundColor Yellow
    Write-Host "  TOken_size=512" -ForegroundColor Yellow
    Write-Host "  Supabase_api=sb_secret_YOUR_SUPABASE_KEY" -ForegroundColor Yellow
    Write-Host "  Supabase_url=postgresql://user:pass@host:port/postgres" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✅ .env file found" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "Installing dependencies (this may take a few minutes)..." -ForegroundColor Cyan
Write-Host ""
python -m pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "✅ Dependencies installed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  Starting RAG Frontend" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 Opening http://localhost:7862 in your browser..." -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python frontend.py

Read-Host "Press Enter to exit"

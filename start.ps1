# Data Liberation Engine - Quick Start Script
# This script helps you start both the backend and frontend servers

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Data Liberation Engine - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.9 or higher." -ForegroundColor Red
    exit 1
}

# Check if Node.js is installed
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found. Please install Node.js 16 or higher." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Starting Data Liberation Engine..." -ForegroundColor Yellow
Write-Host ""

# Get the script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $scriptPath "backend"
$frontendPath = Join-Path $scriptPath "frontend"

# Start backend in a new window
Write-Host "Starting Backend Server..." -ForegroundColor Yellow
$backendScript = @"
Set-Location '$backendPath'
if (Test-Path 'venv\Scripts\Activate.ps1') {
    .\venv\Scripts\Activate.ps1
    Write-Host 'Backend server starting at http://localhost:8000' -ForegroundColor Green
    uvicorn main:app --reload --port 8000
} else {
    Write-Host 'Virtual environment not found. Please run setup first.' -ForegroundColor Red
    Write-Host 'Run: python -m venv venv' -ForegroundColor Yellow
    Write-Host 'Then: .\venv\Scripts\Activate.ps1' -ForegroundColor Yellow
    Write-Host 'Then: pip install -r requirements.txt' -ForegroundColor Yellow
    pause
}
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

# Wait a bit for backend to start
Start-Sleep -Seconds 3

# Start frontend in a new window
Write-Host "Starting Frontend Server..." -ForegroundColor Yellow
$frontendScript = @"
Set-Location '$frontendPath'
if (Test-Path 'node_modules') {
    Write-Host 'Frontend server starting at http://localhost:3000' -ForegroundColor Green
    npm start
} else {
    Write-Host 'Node modules not found. Please run setup first.' -ForegroundColor Red
    Write-Host 'Run: npm install' -ForegroundColor Yellow
    pause
}
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Servers Starting!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend API: http://localhost:8000" -ForegroundColor Green
Write-Host "API Docs:    http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Frontend:    http://localhost:3000" -ForegroundColor Green
Write-Host ""
Write-Host "Two PowerShell windows will open:" -ForegroundColor Yellow
Write-Host "  1. Backend Server (FastAPI)" -ForegroundColor Yellow
Write-Host "  2. Frontend Server (React)" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C in each window to stop the servers" -ForegroundColor Cyan
Write-Host ""
Write-Host "If this is your first time, check SETUP.md for:" -ForegroundColor Magenta
Write-Host "  - Environment configuration" -ForegroundColor Magenta
Write-Host "  - OAuth credentials setup" -ForegroundColor Magenta
Write-Host "  - Database initialization" -ForegroundColor Magenta

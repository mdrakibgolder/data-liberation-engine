# Data Liberation Engine - Health Check Script
# This script verifies that everything is set up correctly

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Data Liberation Engine - Health Check" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$allGood = $true
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $scriptPath "backend"
$frontendPath = Join-Path $scriptPath "frontend"

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  ✓ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Python not found!" -ForegroundColor Red
    $allGood = $false
}

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "  ✓ Node.js: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Node.js not found!" -ForegroundColor Red
    $allGood = $false
}

# Check npm
try {
    $npmVersion = npm --version 2>&1
    Write-Host "  ✓ npm: v$npmVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ npm not found!" -ForegroundColor Red
    $allGood = $false
}

Write-Host ""

# Check Backend Setup
Write-Host "Checking Backend Setup..." -ForegroundColor Yellow

if (Test-Path (Join-Path $backendPath "venv")) {
    Write-Host "  ✓ Virtual environment exists" -ForegroundColor Green
} else {
    Write-Host "  ✗ Virtual environment not found" -ForegroundColor Red
    Write-Host "    Run: cd backend; python -m venv venv" -ForegroundColor Yellow
    $allGood = $false
}

if (Test-Path (Join-Path $backendPath ".env")) {
    Write-Host "  ✓ .env file exists" -ForegroundColor Green
    
    # Check if SECRET_KEY is set
    $envContent = Get-Content (Join-Path $backendPath ".env") -Raw
    if ($envContent -match "SECRET_KEY=your-secret-key") {
        Write-Host "  ⚠ SECRET_KEY not configured (still using default)" -ForegroundColor Yellow
        Write-Host "    Edit backend\.env and set a secure SECRET_KEY" -ForegroundColor Yellow
    } else {
        Write-Host "  ✓ SECRET_KEY appears to be configured" -ForegroundColor Green
    }
} else {
    Write-Host "  ✗ .env file not found" -ForegroundColor Red
    Write-Host "    Run: cd backend; cp .env.example .env" -ForegroundColor Yellow
    $allGood = $false
}

if (Test-Path (Join-Path $backendPath "data_liberation.db")) {
    Write-Host "  ✓ Database file exists" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Database not initialized" -ForegroundColor Yellow
    Write-Host "    Run: cd backend; python init_db.py" -ForegroundColor Yellow
}

Write-Host ""

# Check Frontend Setup
Write-Host "Checking Frontend Setup..." -ForegroundColor Yellow

if (Test-Path (Join-Path $frontendPath "node_modules")) {
    Write-Host "  ✓ Node modules installed" -ForegroundColor Green
} else {
    Write-Host "  ✗ Node modules not installed" -ForegroundColor Red
    Write-Host "    Run: cd frontend; npm install" -ForegroundColor Yellow
    $allGood = $false
}

if (Test-Path (Join-Path $frontendPath ".env")) {
    Write-Host "  ✓ Frontend .env file exists" -ForegroundColor Green
} else {
    Write-Host "  ✗ Frontend .env file not found" -ForegroundColor Red
    Write-Host "    Run: cd frontend; cp .env.example .env" -ForegroundColor Yellow
    $allGood = $false
}

Write-Host ""

# Check Required Files
Write-Host "Checking Required Files..." -ForegroundColor Yellow

$requiredFiles = @(
    "backend\main.py",
    "backend\models.py",
    "backend\database.py",
    "backend\requirements.txt",
    "frontend\package.json",
    "frontend\src\App.jsx",
    "README.md",
    "SETUP.md"
)

foreach ($file in $requiredFiles) {
    $fullPath = Join-Path $scriptPath $file
    if (Test-Path $fullPath) {
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $file missing!" -ForegroundColor Red
        $allGood = $false
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

if ($allGood) {
    Write-Host "  ✓ All Checks Passed!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Your Data Liberation Engine is ready!" -ForegroundColor Green
    Write-Host ""
    Write-Host "To start the application:" -ForegroundColor Yellow
    Write-Host "  .\start.ps1" -ForegroundColor White
    Write-Host ""
    Write-Host "Then visit: http://localhost:3000" -ForegroundColor Cyan
} else {
    Write-Host "  ✗ Some Issues Found" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Please address the issues above." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Quick fix - run setup:" -ForegroundColor Yellow
    Write-Host "  .\setup.ps1" -ForegroundColor White
    Write-Host ""
    Write-Host "For detailed instructions, see:" -ForegroundColor Yellow
    Write-Host "  SETUP.md" -ForegroundColor White
}

Write-Host ""

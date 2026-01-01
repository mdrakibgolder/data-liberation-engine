# Data Liberation Engine - Setup Script
# Run this script to set up the project for the first time

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Data Liberation Engine - Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $scriptPath "backend"
$frontendPath = Join-Path $scriptPath "frontend"

# Backend Setup
Write-Host "Setting up Backend..." -ForegroundColor Yellow
Set-Location $backendPath

# Create virtual environment
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}

# Activate and install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Cyan
& .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Write-Host "✓ Python dependencies installed" -ForegroundColor Green

# Setup .env file
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Cyan
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created" -ForegroundColor Green
    Write-Host "⚠ IMPORTANT: Edit backend\.env and set your SECRET_KEY and OAuth credentials!" -ForegroundColor Yellow
    
    # Generate a secret key
    $secretKey = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
    Write-Host ""
    Write-Host "Generated SECRET_KEY for you:" -ForegroundColor Cyan
    Write-Host $secretKey -ForegroundColor White
    Write-Host "Copy this and paste it in backend\.env" -ForegroundColor Cyan
    Write-Host ""
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Cyan
python init_db.py
Write-Host "✓ Database initialized" -ForegroundColor Green

Write-Host ""

# Frontend Setup
Write-Host "Setting up Frontend..." -ForegroundColor Yellow
Set-Location $frontendPath

# Install npm dependencies
Write-Host "Installing Node.js dependencies (this may take a few minutes)..." -ForegroundColor Cyan
npm install
Write-Host "✓ Node.js dependencies installed" -ForegroundColor Green

# Setup frontend .env
if (-not (Test-Path ".env")) {
    Write-Host "Creating frontend .env file..." -ForegroundColor Cyan
    Copy-Item ".env.example" ".env"
    Write-Host "✓ Frontend .env file created" -ForegroundColor Green
} else {
    Write-Host "✓ Frontend .env file already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit backend\.env and set your SECRET_KEY" -ForegroundColor White
Write-Host "2. (Optional) Add OAuth credentials for platforms you want to support" -ForegroundColor White
Write-Host "3. (Optional) Add OPENAI_API_KEY for AI insights" -ForegroundColor White
Write-Host "4. Run: .\start.ps1 to start the application" -ForegroundColor White
Write-Host ""
Write-Host "Documentation:" -ForegroundColor Cyan
Write-Host "- README.md for overview" -ForegroundColor White
Write-Host "- SETUP.md for detailed setup instructions" -ForegroundColor White
Write-Host ""

# Return to root directory
Set-Location $scriptPath

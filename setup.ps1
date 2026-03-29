# PowerShell setup script for Windows

Write-Host "🚀 Secure RAG System - Complete Setup" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

# Check Python
Write-Host "`nChecking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "✓ Found $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Check Node
Write-Host "`nChecking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✓ Found Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "`nCreating Python virtual environment..." -ForegroundColor Yellow
python -m venv venv
.\venv\Scripts\Activate.ps1
Write-Host "✓ Virtual environment created" -ForegroundColor Green

# Install backend dependencies
Write-Host "`nInstalling backend dependencies..." -ForegroundColor Yellow
Set-Location backend
pip install -q -r requirements.txt
Write-Host "✓ Backend dependencies installed" -ForegroundColor Green

# Setup environment file
if (-not (Test-Path ".env")) {
    Write-Host "`nSetting up environment file..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✓ Created .env file" -ForegroundColor Green
    Write-Host "⚠️  Please edit backend\.env and add your OPENAI_API_KEY" -ForegroundColor Yellow
    Read-Host "Press Enter after you've added your API key"
}

Set-Location ..

# Build vector index
Write-Host "`nBuilding vector index..." -ForegroundColor Yellow
python -m backend.scripts.ingest
Write-Host "✓ Vector index built" -ForegroundColor Green

# Install frontend dependencies
Write-Host "`nInstalling frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
npm install
Set-Location ..
Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green

# Complete
Write-Host "`n======================================" -ForegroundColor Green
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "To start the system:" -ForegroundColor Cyan
Write-Host ""
Write-Host "Terminal 1 (Backend):" -ForegroundColor White
Write-Host "  .\venv\Scripts\Activate.ps1"
Write-Host "  uvicorn backend.app:app --reload"
Write-Host ""
Write-Host "Terminal 2 (Frontend):" -ForegroundColor White
Write-Host "  cd frontend"
Write-Host "  npm run dev"
Write-Host ""
Write-Host "Then open: http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "📚 Documentation:" -ForegroundColor Yellow
Write-Host "  - QUICK_START.md - Get running in 5 minutes"
Write-Host "  - README.md - Full documentation"
Write-Host "  - ARCHITECTURE.md - Design decisions"
Write-Host ""

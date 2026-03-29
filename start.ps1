# PowerShell startup script for Windows

Write-Host "🚀 Starting Secure RAG System..." -ForegroundColor Green

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install backend dependencies
Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
Set-Location backend
pip install -q -r requirements.txt
Set-Location ..

# Check if .env exists
if (-not (Test-Path "backend\.env")) {
    Write-Host "⚠️  Warning: backend\.env not found" -ForegroundColor Red
    Write-Host "Please copy backend\.env.example to backend\.env and add your OPENAI_API_KEY"
    exit 1
}

# Check if index exists
if (-not (Test-Path "backend\data\processed\faiss_index")) {
    Write-Host "Building vector index..." -ForegroundColor Yellow
    python -m backend.scripts.ingest
}

# Start backend in background
Write-Host "Starting backend server..." -ForegroundColor Yellow
$backend = Start-Process -FilePath "uvicorn" -ArgumentList "backend.app:app --reload" -PassThru -NoNewWindow

# Wait for backend to start
Start-Sleep -Seconds 3

# Install frontend dependencies
Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
if (-not (Test-Path "node_modules")) {
    npm install
}

# Start frontend
Write-Host "Starting frontend server..." -ForegroundColor Yellow
Write-Host "`n✅ System starting!" -ForegroundColor Green
Write-Host "Backend: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop all services`n" -ForegroundColor Yellow

npm run dev

# Cleanup on exit
Stop-Process -Id $backend.Id -Force

# BhashaIQ Quick Setup and Test Script
# This script will setup and test the BhashaIQ system

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  BhashaIQ Setup and Test" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Check Python
Write-Host "Step 1: Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "✓ Found: $pythonVersion" -ForegroundColor Green

# Step 2: Check if .env exists
Write-Host "`nStep 2: Checking environment file..." -ForegroundColor Yellow
if (-Not (Test-Path .env)) {
    Write-Host "Creating .env from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✓ .env file created" -ForegroundColor Green
    Write-Host "`n⚠ IMPORTANT: Edit .env and add your OPENAI_API_KEY" -ForegroundColor Red
    Write-Host "   Get your key from: https://platform.openai.com/api-keys`n" -ForegroundColor Yellow
    
    $response = Read-Host "Do you want to open .env in notepad now? (y/n)"
    if ($response -eq 'y') {
        notepad .env
        Write-Host "`nWaiting for you to add API key..." -ForegroundColor Yellow
        Read-Host "Press Enter when done"
    }
} else {
    Write-Host "✓ .env file exists" -ForegroundColor Green
}

# Step 3: Check if venv exists
Write-Host "`nStep 3: Checking virtual environment..." -ForegroundColor Yellow
if (-Not (Test-Path venv)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment exists" -ForegroundColor Green
}

# Step 4: Activate venv and install dependencies
Write-Host "`nStep 4: Installing dependencies..." -ForegroundColor Yellow
Write-Host "(This may take 3-5 minutes on first run)" -ForegroundColor Gray

& "venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
$installResult = & "venv\Scripts\pip.exe" install -r requirements.txt --quiet 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "⚠ Some packages may have issues, but continuing..." -ForegroundColor Yellow
}

# Step 5: Check PostgreSQL
Write-Host "`nStep 5: Checking database..." -ForegroundColor Yellow
Write-Host "Options:" -ForegroundColor Gray
Write-Host "  1. Use Docker (Recommended - no PostgreSQL installation needed)" -ForegroundColor Gray
Write-Host "  2. Use local PostgreSQL (Must be installed separately)" -ForegroundColor Gray

$dbChoice = Read-Host "`nWhich option do you want? (1/2)"

if ($dbChoice -eq '1') {
    Write-Host "`nChecking Docker..." -ForegroundColor Yellow
    $dockerCheck = docker --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Docker found: $dockerCheck" -ForegroundColor Green
        Write-Host "`nStarting services with Docker Compose..." -ForegroundColor Yellow
        docker-compose up -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Services started successfully!" -ForegroundColor Green
            Write-Host "`nWaiting for database to be ready..." -ForegroundColor Yellow
            Start-Sleep -Seconds 10
            
            Write-Host "`n========================================" -ForegroundColor Cyan
            Write-Host "  🎉 BhashaIQ is running!" -ForegroundColor Cyan
            Write-Host "========================================`n" -ForegroundColor Cyan
            
            Write-Host "✓ API: http://localhost:8000" -ForegroundColor Green
            Write-Host "✓ API Docs: http://localhost:8000/docs" -ForegroundColor Green
            Write-Host "✓ Database: PostgreSQL on port 5432`n" -ForegroundColor Green
            
            # Test health endpoint
            Write-Host "Testing API health..." -ForegroundColor Yellow
            Start-Sleep -Seconds 5
            try {
                $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -ErrorAction Stop
                Write-Host "✓ API is healthy!" -ForegroundColor Green
                Write-Host "  Status: $($health.status)" -ForegroundColor Gray
            } catch {
                Write-Host "⚠ API not responding yet, may need more time to start" -ForegroundColor Yellow
            }
            
            Write-Host "`n========================================" -ForegroundColor Cyan
            Write-Host "  Next Steps:" -ForegroundColor Cyan
            Write-Host "========================================`n" -ForegroundColor Cyan
            Write-Host "1. Test with sample data:" -ForegroundColor White
            Write-Host "   python scripts/test_upload.py`n" -ForegroundColor Gray
            Write-Host "2. Run interactive demo:" -ForegroundColor White
            Write-Host "   python scripts/demo_interactive.py`n" -ForegroundColor Gray
            Write-Host "3. View API documentation:" -ForegroundColor White
            Write-Host "   Open: http://localhost:8000/docs`n" -ForegroundColor Gray
            Write-Host "4. Stop services:" -ForegroundColor White
            Write-Host "   docker-compose down`n" -ForegroundColor Gray
            
        } else {
            Write-Host "✗ Failed to start Docker services" -ForegroundColor Red
            Write-Host "Check Docker Desktop is running" -ForegroundColor Yellow
        }
    } else {
        Write-Host "✗ Docker not found!" -ForegroundColor Red
        Write-Host "`nPlease install Docker Desktop:" -ForegroundColor Yellow
        Write-Host "https://www.docker.com/products/docker-desktop`n" -ForegroundColor Cyan
    }
} else {
    Write-Host "`n⚠ Local PostgreSQL setup requires manual configuration" -ForegroundColor Yellow
    Write-Host "See SETUP.md for detailed instructions" -ForegroundColor Gray
    Write-Host "`nBasic steps:" -ForegroundColor White
    Write-Host "1. Install PostgreSQL 14+" -ForegroundColor Gray
    Write-Host "2. Install pgvector extension" -ForegroundColor Gray
    Write-Host "3. Create database: CREATE DATABASE bhashaiq;" -ForegroundColor Gray
    Write-Host "4. Update DATABASE_URL in .env" -ForegroundColor Gray
    Write-Host "5. Run: alembic upgrade head" -ForegroundColor Gray
    Write-Host "6. Run: python src/main.py`n" -ForegroundColor Gray
}

Write-Host "`nSetup script complete!" -ForegroundColor Green

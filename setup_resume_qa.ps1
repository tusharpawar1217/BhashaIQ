# Adaptive RAG Resume Q&A - Quick Setup Script

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  Adaptive RAG - Resume Q&A Setup" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "✓ Found: $pythonVersion" -ForegroundColor Green

# Create .env if missing
Write-Host "`nChecking environment file..." -ForegroundColor Yellow
if (-Not (Test-Path .env)) {
    if (Test-Path .env.example) {
        Copy-Item .env.example .env
        Write-Host "✓ Created .env from template" -ForegroundColor Green
    } else {
        Write-Host "✗ .env.example not found!" -ForegroundColor Red
        exit 1
    }
    
    Write-Host "`n⚠ IMPORTANT: Add your OPENAI_API_KEY to .env" -ForegroundColor Red
    Write-Host "   Get key from: https://platform.openai.com/api-keys`n" -ForegroundColor Yellow
    
    $response = Read-Host "Open .env in notepad now? (y/n)"
    if ($response -eq 'y') {
        notepad .env
        Write-Host "`nWaiting for you to add API key..." -ForegroundColor Yellow
        Read-Host "Press Enter when done"
    }
} else {
    Write-Host "✓ .env file exists" -ForegroundColor Green
}

# Check Docker
Write-Host "`nChecking Docker..." -ForegroundColor Yellow
$dockerCheck = docker --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Docker found: $dockerCheck" -ForegroundColor Green
    
    Write-Host "`nDo you want to start with Docker? (Recommended)" -ForegroundColor Yellow
    Write-Host "  - Automatically sets up MongoDB" -ForegroundColor Gray
    Write-Host "  - Runs API and Streamlit" -ForegroundColor Gray
    Write-Host "  - Single command deployment`n" -ForegroundColor Gray
    
    $dockerChoice = Read-Host "Start with Docker? (y/n)"
    
    if ($dockerChoice -eq 'y') {
        Write-Host "`nStarting services with Docker Compose..." -ForegroundColor Yellow
        docker-compose up -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "`n✓ Services started!" -ForegroundColor Green
            Write-Host "`nWaiting for services to initialize..." -ForegroundColor Yellow
            Start-Sleep -Seconds 15
            
            Write-Host "`n========================================" -ForegroundColor Cyan
            Write-Host "  🎉 Adaptive RAG is Running!" -ForegroundColor Cyan
            Write-Host "========================================`n" -ForegroundColor Cyan
            
            Write-Host "✓ Streamlit UI: http://localhost:8501" -ForegroundColor Green
            Write-Host "✓ FastAPI Backend: http://localhost:8000" -ForegroundColor Green
            Write-Host "✓ API Docs: http://localhost:8000/docs" -ForegroundColor Green
            Write-Host "✓ MongoDB: localhost:27017`n" -ForegroundColor Green
            
            # Test health
            try {
                $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -ErrorAction Stop
                Write-Host "✓ API health check passed!" -ForegroundColor Green
            } catch {
                Write-Host "⚠ API not responding yet, may need more time" -ForegroundColor Yellow
            }
            
            Write-Host "`n========================================" -ForegroundColor Cyan
            Write-Host "  How to Use:" -ForegroundColor Cyan
            Write-Host "========================================`n" -ForegroundColor Cyan
            Write-Host "1. Open: http://localhost:8501" -ForegroundColor White
            Write-Host "2. Login or create account" -ForegroundColor White
            Write-Host "3. Upload your resume (PDF or TXT)" -ForegroundColor White
            Write-Host "4. Ask questions about your resume!" -ForegroundColor White
            Write-Host "`nExample questions:" -ForegroundColor Gray
            Write-Host "  • What is my work experience?" -ForegroundColor Gray
            Write-Host "  • What skills do I have?" -ForegroundColor Gray
            Write-Host "  • Tell me about my education" -ForegroundColor Gray
            Write-Host "  • Summarize my resume`n" -ForegroundColor Gray
            
            Write-Host "To stop services: docker-compose down`n" -ForegroundColor Yellow
        } else {
            Write-Host "✗ Failed to start Docker services" -ForegroundColor Red
            Write-Host "Make sure Docker Desktop is running" -ForegroundColor Yellow
        }
    } else {
        Write-Host "`nSkipping Docker deployment" -ForegroundColor Gray
        Write-Host "To start manually, see QUICKSTART_RESUME_QA.md" -ForegroundColor Yellow
    }
} else {
    Write-Host "⚠ Docker not found" -ForegroundColor Yellow
    Write-Host "`nOption 1: Install Docker Desktop" -ForegroundColor White
    Write-Host "  https://www.docker.com/products/docker-desktop" -ForegroundColor Cyan
    Write-Host "`nOption 2: Run locally (manual setup)" -ForegroundColor White
    Write-Host "  See QUICKSTART_RESUME_QA.md for instructions`n" -ForegroundColor Gray
}

Write-Host "`nSetup script complete!" -ForegroundColor Green

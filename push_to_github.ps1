# Push Adaptive-Rag to Your GitHub Repository

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  Push Adaptive-Rag to GitHub" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check if we're in the right directory
if (-Not (Test-Path "src\main.py")) {
    Write-Host "✗ Error: Not in Adaptive-Rag directory!" -ForegroundColor Red
    Write-Host "Please run this from: Adaptive-Rag\" -ForegroundColor Yellow
    exit 1
}

Write-Host "Step 1: Check current remote" -ForegroundColor Yellow
$currentRemote = git remote -v 2>&1
Write-Host $currentRemote -ForegroundColor Gray

Write-Host "`nStep 2: Create GitHub repository" -ForegroundColor Yellow
Write-Host "Go to: https://github.com/new" -ForegroundColor Cyan
Write-Host "`nRepository settings:" -ForegroundColor White
Write-Host "  Name: Adaptive-Rag-Resume-QA" -ForegroundColor Gray
Write-Host "  Description: Intelligent Resume Q&A Chatbot with RAG" -ForegroundColor Gray
Write-Host "  Visibility: Public" -ForegroundColor Gray
Write-Host "  ❌ DO NOT initialize with README" -ForegroundColor Red
Write-Host "`nClick 'Create repository'`n" -ForegroundColor Gray

$created = Read-Host "Have you created the repository? (y/n)"

if ($created -ne 'y') {
    Write-Host "`n⚠ Create the repository first, then run this script again" -ForegroundColor Yellow
    exit 0
}

Write-Host "`nStep 3: Enter your repository URL" -ForegroundColor Yellow
Write-Host "Example: https://github.com/tusharpawar1217/Adaptive-Rag-Resume-QA.git" -ForegroundColor Gray
$repoUrl = Read-Host "Repository URL"

if ([string]::IsNullOrWhiteSpace($repoUrl)) {
    Write-Host "✗ Error: Repository URL is required!" -ForegroundColor Red
    exit 1
}

Write-Host "`nStep 4: Update remote" -ForegroundColor Yellow

# Remove old remote if exists
Write-Host "Removing old remote..." -ForegroundColor Gray
git remote remove origin 2>$null

# Add new remote
Write-Host "Adding your remote..." -ForegroundColor Gray
git remote add origin $repoUrl

# Verify
Write-Host "`nNew remote:" -ForegroundColor Green
git remote -v

Write-Host "`nStep 5: Push to GitHub" -ForegroundColor Yellow
$pushConfirm = Read-Host "Ready to push? (y/n)"

if ($pushConfirm -eq 'y') {
    Write-Host "`nPushing to GitHub..." -ForegroundColor Gray
    git push -u origin main
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n========================================" -ForegroundColor Cyan
        Write-Host "  ✅ SUCCESS!" -ForegroundColor Green
        Write-Host "========================================`n" -ForegroundColor Cyan
        
        Write-Host "Your repository is now on GitHub!" -ForegroundColor Green
        $viewUrl = $repoUrl -replace '\.git$', ''
        Write-Host "View at: $viewUrl" -ForegroundColor Cyan
        
        Write-Host "`nNext steps:" -ForegroundColor White
        Write-Host "  1. Add a README badge" -ForegroundColor Gray
        Write-Host "  2. Set repository description" -ForegroundColor Gray
        Write-Host "  3. Add topics/tags" -ForegroundColor Gray
        Write-Host "  4. Share with others!`n" -ForegroundColor Gray
        
        # Try to open in browser
        $openBrowser = Read-Host "Open repository in browser? (y/n)"
        if ($openBrowser -eq 'y') {
            Start-Process $viewUrl
        }
    } else {
        Write-Host "`n✗ Push failed!" -ForegroundColor Red
        Write-Host "Common issues:" -ForegroundColor Yellow
        Write-Host "  1. Authentication required - use Personal Access Token" -ForegroundColor Gray
        Write-Host "     Get from: https://github.com/settings/tokens" -ForegroundColor Cyan
        Write-Host "  2. Repository doesn't exist - create it first" -ForegroundColor Gray
        Write-Host "  3. Wrong URL - check the repository URL`n" -ForegroundColor Gray
    }
} else {
    Write-Host "`n⚠ Push cancelled. Run this script again when ready." -ForegroundColor Yellow
}

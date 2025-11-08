# Git Setup Script for queuectl-project
# Run this script to initialize git and prepare for push

Write-Host "Setting up Git repository..." -ForegroundColor Green

# Check if git is available
try {
    $gitVersion = git --version
    Write-Host "Git found: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Git is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "Or use GitHub Desktop: https://desktop.github.com/" -ForegroundColor Yellow
    exit 1
}

# Initialize git if not already initialized
if (-not (Test-Path .git)) {
    Write-Host "Initializing git repository..." -ForegroundColor Cyan
    git init
    Write-Host "Git repository initialized" -ForegroundColor Green
} else {
    Write-Host "Git repository already initialized" -ForegroundColor Yellow
}

# Add all files
Write-Host "Adding files to git..." -ForegroundColor Cyan
git add .

# Check if there are changes to commit
$status = git status --porcelain
if ($status) {
    Write-Host "Committing changes..." -ForegroundColor Cyan
    git commit -m "Initial commit: queuectl project with CLI, workers, SQLite storage, retry logic, and DLQ"
    Write-Host "Changes committed" -ForegroundColor Green
} else {
    Write-Host "No changes to commit" -ForegroundColor Yellow
}

# Show current status
Write-Host "`nCurrent git status:" -ForegroundColor Cyan
git status

Write-Host "`nNext steps:" -ForegroundColor Green
Write-Host "1. Create a repository on GitHub (if you haven't already)" -ForegroundColor White
Write-Host "2. Add the remote: git remote add origin <your-repo-url>" -ForegroundColor White
Write-Host "3. Push: git push -u origin main" -ForegroundColor White
Write-Host "`nOr if you already have a remote:" -ForegroundColor Yellow
Write-Host "   git remote -v  (to check existing remotes)" -ForegroundColor White
Write-Host "   git push -u origin main  (to push)" -ForegroundColor White


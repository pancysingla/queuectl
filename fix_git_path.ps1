# Fix Git PATH Issue
# This script helps add Git to your PowerShell PATH

Write-Host "Checking for Git installation..." -ForegroundColor Cyan

# Common Git installation paths
$gitPaths = @(
    "C:\Program Files\Git\bin\git.exe",
    "C:\Program Files (x86)\Git\bin\git.exe",
    "$env:LOCALAPPDATA\Programs\Git\bin\git.exe"
)

$gitFound = $false
$gitPath = $null

foreach ($path in $gitPaths) {
    if (Test-Path $path) {
        $gitFound = $true
        $gitPath = Split-Path (Split-Path $path)
        Write-Host "Found Git at: $gitPath" -ForegroundColor Green
        break
    }
}

if (-not $gitFound) {
    Write-Host "Git not found in common locations." -ForegroundColor Red
    Write-Host "Please check if Git is installed or install it from: https://git-scm.com/download/win" -ForegroundColor Yellow
    
    # Try to find it in PATH
    Write-Host "`nSearching for git.exe in system..." -ForegroundColor Cyan
    $gitExe = Get-Command git.exe -ErrorAction SilentlyContinue
    if ($gitExe) {
        Write-Host "Found git.exe at: $($gitExe.Source)" -ForegroundColor Green
        $gitPath = Split-Path (Split-Path $gitExe.Source)
    } else {
        Write-Host "Git executable not found." -ForegroundColor Red
        exit 1
    }
}

# Add to PATH for current session
$currentPath = $env:PATH
if ($currentPath -notlike "*$gitPath\bin*") {
    Write-Host "`nAdding Git to PATH for this session..." -ForegroundColor Cyan
    $env:PATH = "$gitPath\bin;$env:PATH"
    Write-Host "PATH updated for current session" -ForegroundColor Green
}

# Test git
Write-Host "`nTesting git command..." -ForegroundColor Cyan
try {
    $version = git --version
    Write-Host "SUCCESS: $version" -ForegroundColor Green
    Write-Host "`nGit is now available in this PowerShell session!" -ForegroundColor Green
    Write-Host "`nTo make this permanent, add this to your PATH:" -ForegroundColor Yellow
    Write-Host "$gitPath\bin" -ForegroundColor White
} catch {
    Write-Host "ERROR: Git still not working" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
}

Write-Host "`nYou can now run git commands in this PowerShell window." -ForegroundColor Cyan
Write-Host "To initialize your repo, run:" -ForegroundColor Yellow
Write-Host "  git init" -ForegroundColor White
Write-Host "  git add ." -ForegroundColor White
Write-Host "  git commit -m 'Initial commit'" -ForegroundColor White


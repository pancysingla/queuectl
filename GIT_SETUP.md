# Git Setup Guide

## Option 1: Install Git for Windows (Recommended)

1. **Download Git for Windows:**
   - Visit: https://git-scm.com/download/win
   - Download and run the installer
   - Use default settings (recommended)

2. **After installation, restart your terminal/PowerShell**

3. **Then run these commands:**

```powershell
# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: queuectl project"

# Create a repository on GitHub (go to github.com and create new repo)

# Add remote (replace YOUR_USERNAME and REPO_NAME)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

## Option 2: Use GitHub Desktop (Easier GUI)

1. **Download GitHub Desktop:**
   - Visit: https://desktop.github.com/
   - Install and sign in with your GitHub account

2. **In GitHub Desktop:**
   - Click "File" → "Add Local Repository"
   - Select this folder: `C:\Users\WELCOME\Desktop\queuectl-project`
   - Click "Publish repository" to push to GitHub

## Option 3: Use PowerShell Script

If you install Git, you can run the setup script:

```powershell
.\setup_git.ps1
```

Then follow the instructions it prints.

## Quick Commands (After Git is Installed)

```powershell
# Initialize and commit
git init
git add .
git commit -m "Initial commit: queuectl project"

# Connect to GitHub (create repo first on github.com)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

## What Gets Committed

The `.gitignore` file ensures these are NOT committed:
- `__pycache__/` - Python cache files
- `*.pyc` - Compiled Python files
- `queuectl.db` - Database file (created at runtime)
- `workers.json` - Worker tracking (created at runtime)
- `config.json` - Config file (created at runtime)
- `job_logs/` - Job logs directory
- `.env` - Environment variables

All source code, tests, scripts, and documentation WILL be committed.


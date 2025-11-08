# PowerShell Commands to Push to GitHub

## Step 1: Install Git (if not already installed)
Download from: https://git-scm.com/download/win
After installation, **restart PowerShell**.

## Step 2: Verify Git is installed
```powershell
git --version
```
You should see something like: `git version 2.x.x`

## Step 3: Navigate to your project (if not already there)
```powershell
cd C:\Users\WELCOME\Desktop\queuectl-project
```

## Step 4: Initialize Git repository
```powershell
git init
```

## Step 5: Add all files
```powershell
git add .
```

## Step 6: Create initial commit
```powershell
git commit -m "Initial commit: queuectl project"
```

## Step 7: Create repository on GitHub
1. Go to https://github.com
2. Click the "+" icon → "New repository"
3. Name it (e.g., "queuectl-project")
4. **DO NOT** initialize with README (you already have one)
5. Click "Create repository"

## Step 8: Connect to GitHub and push
Replace `YOUR_USERNAME` and `REPO_NAME` with your actual GitHub username and repository name:

```powershell
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

## Example (if your username is "johndoe" and repo is "queuectl-project"):
```powershell
git remote add origin https://github.com/johndoe/queuectl-project.git
git branch -M main
git push -u origin main
```

## If you get authentication error:
GitHub now requires a Personal Access Token instead of password:
1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select "repo" scope
4. Copy the token
5. Use the token as your password when pushing

## Quick Copy-Paste (All at once):
```powershell
git init
git add .
git commit -m "Initial commit: queuectl project"
git branch -M main
# Then add your remote and push (see Step 8 above)
```


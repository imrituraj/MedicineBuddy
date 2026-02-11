# deploy_helper.ps1 - Comparison System Deployment Helper

Write-Host "Initializing Git Repository..."
git init
git add .
git commit -m "Initial commit: MedicineBuddy v1.0"

Write-Host "✅ Git repository initialized."
Write-Host "---------------------------------------------------"
Write-Host "NEXT STEPS:"
Write-Host "1. Create a repo on GitHub."
Write-Host "2. Run: git remote add origin <your-repo-url>"
Write-Host "3. Run: git push -u origin main"
Write-Host "4. Connect the repo to Railway.app"
Write-Host "---------------------------------------------------"
Write-Host "See walkthrough.md for full details."

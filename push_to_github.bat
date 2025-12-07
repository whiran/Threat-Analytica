@echo off
REM Quick script to push Threat-Analytica to GitHub
echo.
echo ====================================
echo  Pushing to GitHub: Threat-Analytica
echo ====================================
echo.

REM Check if remote exists
git remote -v

echo.
echo INSTRUCTIONS:
echo -------------
echo 1. First, create the repository on GitHub:
echo    - Go to: https://github.com/new
echo    - Repository name: Threat-Analytica
echo    - Description: Cybersecurity RSS Feed Monitoring with Threat Intelligence Dashboard
echo    - Choose Public or Private
echo    - DO NOT initialize with README (we have one)
echo    - Click "Create repository"
echo.
echo 2. Then, run this command to push:
echo.
echo    git push -u origin main
echo.
echo 3. You'll be prompted to authenticate with GitHub
echo.

pause

REM Uncomment the line below after creating the GitHub repository
REM git push -u origin main

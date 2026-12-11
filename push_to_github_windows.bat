@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [VLAM] Working directory locked to: %CD%
if /I "%CD%"=="C:\Windows\System32" (
    echo [ERROR] System32 folder blocked for safety. Unzip to Desktop first.
    pause
    exit /b 1
)
if not exist ".git" (
    git init -b main
)
git branch -M main
git add -A
git commit -m "Add VLAM 18-chapter interactive simulator, Colab workbook, fixtures, and labs"
git remote remove origin 2>nul
git remote add origin https://github.com/jaeyong-planner/vlam-service-labs.git
git push -u origin main
echo.
echo [DONE] Push complete: https://github.com/jaeyong-planner/vlam-service-labs
pause

@echo off
REM =====================================================================
REM  push-to-github.bat
REM
REM  This script takes the agentforce-compliance folder you just extracted
REM  and pushes it to GitHub as a new public repository under your account.
REM
REM  Prerequisites (one-time setup, only needed if you haven't done this before):
REM    1. Install Git for Windows: https://git-scm.com/download/win
REM    2. Install GitHub CLI: https://cli.github.com/
REM    3. Run "gh auth login" once and authenticate with your abhayla account
REM
REM  If those three are done, this script is the only thing you need to run.
REM  It's idempotent: if the repo already exists, it pushes an update instead.
REM =====================================================================

setlocal enabledelayedexpansion

REM Move to the script's own directory so it works regardless of where it's run from
cd /d "%~dp0"

echo.
echo === agentforce-compliance: GitHub publish script ===
echo.

REM --- Sanity checks ---
where git >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git is not installed or not on PATH.
    echo Install from: https://git-scm.com/download/win
    pause
    exit /b 1
)

where gh >nul 2>&1
if errorlevel 1 (
    echo [ERROR] GitHub CLI ^(gh^) is not installed or not on PATH.
    echo Install from: https://cli.github.com/
    pause
    exit /b 1
)

gh auth status >nul 2>&1
if errorlevel 1 (
    echo [ERROR] You are not logged into GitHub CLI.
    echo Run: gh auth login
    echo Then re-run this script.
    pause
    exit /b 1
)

REM --- Configure git user if not set globally ---
git config user.name >nul 2>&1
if errorlevel 1 (
    git config user.name "Abhay Kumar Maurya"
)
git config user.email >nul 2>&1
if errorlevel 1 (
    git config user.email "contact@agentforce-compliance.dev"
)

REM --- Initialize repo if not already a repo ---
if not exist ".git" (
    echo Initializing git repository...
    git init -b main
    if errorlevel 1 (
        echo [ERROR] git init failed.
        pause
        exit /b 1
    )
)

REM --- Stage and commit ---
echo Staging files...
git add .

REM Check if there is anything to commit
git diff --cached --quiet
if errorlevel 1 (
    echo Committing...
    git commit -m "Initial v0.1 release: SEBI rule pack + Claude reviewer + tests"
) else (
    echo Nothing new to commit.
)

REM --- Create or push to GitHub repo ---
gh repo view abhayla/agentforce-compliance >nul 2>&1
if errorlevel 1 (
    echo Creating new public repo at github.com/abhayla/agentforce-compliance ...
    gh repo create abhayla/agentforce-compliance --public --source=. --remote=origin --description "Audit-defensible AI agent decisions for regulated industries. Reviews Salesforce Agentforce and any LLM-based agent against codified compliance rules." --push
    if errorlevel 1 (
        echo [ERROR] Repo creation failed. See message above.
        pause
        exit /b 1
    )
) else (
    echo Repo already exists. Pushing updates...
    git remote -v | findstr origin >nul 2>&1
    if errorlevel 1 (
        git remote add origin https://github.com/abhayla/agentforce-compliance.git
    )
    git push -u origin main
    if errorlevel 1 (
        echo [ERROR] git push failed.
        pause
        exit /b 1
    )
)

echo.
echo === Done. ===
echo Live at: https://github.com/abhayla/agentforce-compliance
echo.
echo Next steps:
echo   1. Open the URL above in your browser to verify the README renders correctly.
echo   2. Send the URL back in your next chat message so I can prepare the launch posts.
echo.
pause
endlocal

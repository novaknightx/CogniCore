@echo off
title CogniCore — Live Presentation Launcher (Batch 14)
cd /d "%~dp0"

echo ==================================================
echo   CogniCore — Local Cognitive AI Assistant (B14)
echo ==================================================
echo.

REM Check if Ollama is responding; start it if needed
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo Starting Ollama service...
    start "" /B ollama serve
    timeout /t 3 /nobreak >nul
)

echo Launching CogniCore Web UI at http://127.0.0.1:8080 ...
start "" http://127.0.0.1:8080
"%~dp0venv\Scripts\python.exe" web.py --port 8080
pause

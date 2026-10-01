@echo off
title CipherMail - Secure Password and Gmail Alias Generator
cd /d "%~dp0"

REM 1. Check Miniconda3 Python path
if exist "C:\ProgramData\miniconda3\python.exe" (
    "C:\ProgramData\miniconda3\python.exe" desktop_app.py
    if errorlevel 1 (
        echo.
        echo Wystapil blad podczas dzialania aplikacji.
        pause
    )
    exit /b
)

REM 2. Fallback to system Python
python desktop_app.py
if errorlevel 1 (
    echo.
    echo Nie znaleziono Pythona lub wystapil blad uruchamiania.
    pause
)

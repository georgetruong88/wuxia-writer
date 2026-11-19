@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m pip install rich --quiet
python game.py
pause

@echo off
cd /d "%~dp0PROGRAMA_V1"
where py >nul 2>nul
if errorlevel 1 (python studio_server.py) else (py -3 studio_server.py)
pause

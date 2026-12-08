@echo off
setlocal
cd /d "%~dp0"
set "APP=%~dp0INICIAR.exe"
if /I "%PROCESSOR_ARCHITECTURE%"=="ARM64" set "APP=%~dp0INICIAR-ARM64.exe"
if /I "%PROCESSOR_ARCHITEW6432%"=="ARM64" set "APP=%~dp0INICIAR-ARM64.exe"
if not exist "%APP%" (echo Executavel ausente. Extraia novamente o ZIP completo. & pause & exit /b 1)
start "" "%APP%" %*

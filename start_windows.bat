@echo off
title Roblox Lua Injector - r00tedbrain
color 0A

echo ========================================================
echo     ROBLOX LUA INJECTOR - by r00tedbrain
echo ========================================================
echo.

:: Verificar si existe el entorno virtual
if not exist "venv" (
    echo [!] Entorno virtual no encontrado
    echo [*] Ejecutando instalador...
    call install_windows.bat
    if %errorlevel% neq 0 exit /b 1
)

:: Activar entorno virtual
call venv\Scripts\activate.bat

:: Ejecutar GUI
echo [+] Iniciando interfaz grafica...
echo.
python src\gui_simple.py

pause


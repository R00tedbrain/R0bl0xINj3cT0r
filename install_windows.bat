@echo off
title Roblox Lua Injector - Instalador Windows
color 0A

echo ========================================================
echo     ROBLOX LUA INJECTOR - INSTALADOR WINDOWS
echo     2025 r00tedbrain
echo ========================================================
echo.

:: Verificar Python
echo [*] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [-] Python no esta instalado
    echo.
    echo Por favor descarga Python desde:
    echo https://www.python.org/downloads/
    echo.
    echo IMPORTANTE: Marca la casilla "Add Python to PATH" durante la instalacion
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [+] Python encontrado: %PYTHON_VERSION%
echo.

:: Eliminar venv anterior si existe
if exist "venv" (
    echo [*] Eliminando entorno virtual anterior...
    rmdir /s /q venv
)

:: Crear entorno virtual
echo [*] Creando entorno virtual...
python -m venv venv
if %errorlevel% neq 0 (
    echo [-] Error al crear entorno virtual
    pause
    exit /b 1
)
echo [+] Entorno virtual creado
echo.

:: Activar entorno virtual e instalar dependencias
echo [*] Instalando dependencias...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip -q
pip install psutil requests colorama -q

if %errorlevel% neq 0 (
    echo [-] Error al instalar dependencias
    pause
    exit /b 1
)
echo [+] Dependencias instaladas
echo.

:: Crear directorios necesarios
if not exist "scripts\lua" (
    echo [*] Creando directorios...
    mkdir scripts\lua
)

:: Crear script de inicio para Windows
echo [*] Creando script de inicio...
(
echo @echo off
echo title Roblox Lua Injector
echo color 0A
echo echo ========================================================
echo echo     ROBLOX LUA INJECTOR - by r00tedbrain
echo echo ========================================================
echo echo.
echo call venv\Scripts\activate.bat
echo python src\gui_simple.py
echo pause
) > start_windows.bat

echo.
echo ========================================================
echo     INSTALACION COMPLETADA
echo ========================================================
echo.
echo Para iniciar el programa ejecuta:
echo     start_windows.bat
echo.
echo O haz doble clic en start_windows.bat
echo.
pause


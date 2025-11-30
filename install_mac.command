#!/bin/bash

# ========================================================
#     ROBLOX LUA INJECTOR - INSTALADOR MAC
#     2025 r00tedbrain
# ========================================================

clear

echo "========================================================"
echo "    ROBLOX LUA INJECTOR - INSTALADOR MAC"
echo "    2025 r00tedbrain"
echo "========================================================"
echo ""

# Ir al directorio del script
cd "$(dirname "$0")"

# Verificar Python 3
echo "[*] Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "[-] Python 3 no está instalado"
    echo ""
    echo "Instala Python con Homebrew:"
    echo "    brew install python3"
    echo ""
    echo "O descárgalo de: https://www.python.org/downloads/"
    echo ""
    read -p "Presiona Enter para salir..."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1)
echo "[+] $PYTHON_VERSION encontrado"
echo ""

# Eliminar venv anterior si existe
if [ -d "venv" ]; then
    echo "[*] Eliminando entorno virtual anterior..."
    rm -rf venv
fi

# Crear entorno virtual
echo "[*] Creando entorno virtual..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "[-] Error al crear entorno virtual"
    read -p "Presiona Enter para salir..."
    exit 1
fi
echo "[+] Entorno virtual creado"
echo ""

# Activar e instalar dependencias
echo "[*] Instalando dependencias..."
source venv/bin/activate
pip install --upgrade pip -q
pip install psutil requests colorama -q

if [ $? -ne 0 ]; then
    echo "[-] Error al instalar dependencias"
    read -p "Presiona Enter para salir..."
    exit 1
fi
echo "[+] Dependencias instaladas"
echo ""

# Crear directorios necesarios
if [ ! -d "scripts/lua" ]; then
    echo "[*] Creando directorios..."
    mkdir -p scripts/lua
fi

# Hacer ejecutables los scripts
chmod +x start.sh start_cli.sh tools/*.sh 2>/dev/null

echo ""
echo "========================================================"
echo "    INSTALACIÓN COMPLETADA"
echo "========================================================"
echo ""
echo "Para iniciar el programa ejecuta:"
echo "    ./start.sh"
echo ""
echo "O haz doble clic en start.sh"
echo ""
read -p "Presiona Enter para salir..."


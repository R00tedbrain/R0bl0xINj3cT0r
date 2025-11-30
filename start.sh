#!/bin/bash
# Roblox Lua Injector - r00tedbrain 2025

cd "$(dirname "$0")"

# Verificar venv
if [ ! -d "venv" ]; then
    echo "Ejecuta primero: ./install_mac.command"
    exit 1
fi

source venv/bin/activate
python3 src/gui_simple.py

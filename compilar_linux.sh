#!/usr/bin/env bash
# ============================================================
#  SIGEPIROS V1.2.3 - Script de compilación para Linux
# ============================================================
#  Requiere: Python 3.12+ y PyInstaller
#  Genera: dist/Sigepiros-V1.2.3 (ejecutable único)
# ============================================================

set -e

echo "========================================"
echo "  COMPILANDO SIGEPIROS PARA LINUX"
echo "========================================"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 no encontrado. Instala con: sudo apt install python3 python3-pip"
    exit 1
fi

# Instalar dependencias
echo "[1/3] Instalando dependencias..."
python3 -m pip install -r requirements.txt
python3 -m pip install pyinstaller

# Limpiar compilaciones anteriores
echo "[2/3] Limpiando archivos anteriores..."
rm -rf build dist

# Compilar con PyInstaller
echo "[3/3] Compilando ejecutable..."
python3 -m PyInstaller sigepiros.spec --clean --noconfirm

echo ""
echo "========================================"
echo "  COMPILACION EXITOSA"
echo "========================================"
echo "  Ejecutable: dist/Sigepiros-V1.2.3"
echo ""
echo "  Para ejecutar: ./dist/Sigepiros-V1.2.3"

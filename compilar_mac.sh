#!/usr/bin/env bash
# ============================================================
#  SIGEPIROS V1.2.3 - Script de compilación para macOS
# ============================================================
#  Requiere: Python 3.12+ y PyInstaller
#  Genera: dist/Sigepiros-V1.2.3.app y dist/Sigepiros-V1.2.3
# ============================================================

set -e

echo "========================================"
echo "  COMPILANDO SIGEPIROS PARA macOS"
echo "========================================"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 no encontrado. Instala desde python.org o con: brew install python"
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
echo "[3/3] Compilando aplicación..."
python3 -m PyInstaller sigepiros.spec --clean --noconfirm --windowed

echo ""
echo "========================================"
echo "  COMPILACION EXITOSA"
echo "========================================"
echo "  Aplicación: dist/Sigepiros-V1.2.3.app"
echo ""
echo "  Para ejecutar: open dist/Sigepiros-V1.2.3.app"

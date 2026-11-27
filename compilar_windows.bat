@echo off
REM ============================================================
REM  SIGEPIROS V1.2.3 - Script de compilación para Windows
REM ============================================================
REM  Requiere: Python 3.12+ y PyInstaller
REM  Genera: dist\Sigepiros-V1.2.3.exe (ejecutable único)
REM ============================================================

echo.
echo ========================================
echo   COMPILANDO SIGEPIROS PARA WINDOWS
echo ========================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no encontrado. Instala Python 3.12+ desde python.org
    pause
    exit /b 1
)

REM Instalar dependencias
echo [1/3] Instalando dependencias...
python -m pip install -r requirements.txt
python -m pip install pyinstaller

REM Limpiar compilaciones anteriores
echo [2/3] Limpiando archivos anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Compilar con PyInstaller
echo [3/3] Compilando ejecutable...
python -m PyInstaller sigepiros.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo [ERROR] La compilación falló.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   COMPILACION EXITOSA
echo ========================================
echo   Ejecutable: dist\Sigepiros-V1.2.3.exe
echo.
pause

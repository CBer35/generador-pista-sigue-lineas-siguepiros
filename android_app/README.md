# SIGEPIROS para Android

Esta carpeta contiene la versión Android del generador de pistas SIGEPIROS, adaptada con **Kivy** y **Buildozer**.

## Requisitos

- Linux (Ubuntu 20.04+ recomendado) o WSL2
- Python 3.10+
- Java JDK 17
- Android SDK / NDK
- Buildozer

## Compilación rápida

```bash
# 1. Instalar buildozer
pip install buildozer cython

# 2. Instalar dependencias del sistema (Ubuntu/Debian)
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip \
    autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
    libncursesw5-dev cmake libffi-dev libssl-dev

# 3. Compilar
cd android_app
buildozer android debug
```

El APK se generará en `android_app/bin/sigepiros-1.2.3-debug.apk`.

## Instalación en el dispositivo

```bash
adb install bin/sigepiros-1.2.3-debug.apk
```

O copia el APK al teléfono y ábrelo para instalarlo manualmente.

## Estructura

```
android_app/
├── main.py                 # Interfaz Kivy
├── pista_creator.py        # Motor de generación (adaptado sin ImageQt)
├── config_pista.yaml       # Definición de las 19 piezas
├── 0.png … 18.png          # Imágenes de las piezas
├── presentacion.png        # Pantalla de bienvenida
└── buildozer.spec          # Configuración de Buildozer
```

## Notas

- La interfaz Android usa **Kivy** en lugar de PySide6 (Qt no está disponible en Android de forma sencilla).
- El motor de generación (`pista_creator.py`) es el mismo que en escritorio, pero sin la dependencia de `ImageQt`.
- La generación se ejecuta en un hilo separado para no bloquear la interfaz.
- Las imágenes se guardan en `Pictures/` o `Download/` del dispositivo.

## Compilación automática

El workflow de GitHub Actions (`.github/workflows/build.yml`) incluye un job `build-android` que intenta compilar el APK usando Buildozer. Si el SDK/NDK no está disponible, el job se marca como `continue-on-error` y no bloquea el release.

## Autoría

- **Proyecto original:** https://github.com/eduroboticave/sigepiros
- **Apoyo institucional:** MINCYT — https://mincyt.gob.ve/
- **Licencia:** CC BY-NC-SA 4.0

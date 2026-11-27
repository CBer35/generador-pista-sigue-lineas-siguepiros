# Generador de Pistas SIGEPIROS

> **Generador de pistas para robot seguidor de líneas - SIGEPIROS V1.2.3**

<div align="center">

![SIGEPIROS Logo](presentacion.png)

**Creado con el apoyo del MINCYT**
Ministerio de Ciencia, Tecnología e Innovación de Venezuela

Venezuela

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue)](https://www.python.org/downloads/)
[![PySide6](https://img.shields.io/badge/PySide6-6.8.2.1-green)](https://pypi.org/project/PySide6/)
[![License](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-orange)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

</div>

---

## 📖 Descripción del Proyecto

SIGEPIROS (Sistema Generador de Pistas para Robótica Educativa) es una herramienta diseñada para generar pistas de seguimiento de líneas para robots educativos. El sistema permite crear pistas con diferentes niveles de complejidad, incluyendo:
- **Nivel Aventura**: Principiantes (3x3 - 4x4)
- **Nivel Desafío**: Intermedio (5x3 - 6x6 con intersecciones)
- **Nivel Innovación**: Avanzado (5x4 - 6x6 con múltiples intersecciones)

El programa genera pistas visuales que pueden ser impresas y utilizadas por robots seguidores de línea en competencias educativas.

## 📥 Descargas

Binarios listos para usar en la sección de **[Releases](https://github.com/CBer35/generador-pista-sigue-lineas-siguepiros/releases/latest)**:

| Plataforma | Archivo |
|------------|---------|
| 🪟 Windows | `Sigepiros-V1.2.3.exe` |
| 🐧 Linux | `Sigepiros-V1.2.3-Linux` (dar permisos con `chmod +x`) |
| 🤖 Android | `Sigepiros-V1.2.3-Android.apk` (app nativa Kotlin, ~1 MB) |

> 🌐 Página del proyecto: https://cber35.github.io/generador-pista-sigue-lineas-siguepiros/

## 🤖 Funciones Principales

### 1. **main_1.py** - Interfaz Gráfica
La aplicación principal se estructura en las siguientes clases:

| Clase | Función Principal |
|-------|-------------------|
| `Worker` | Hilo de ejecución en segundo plano para generación asíncrona de pistas |
| `ImageViewerWindow` | Ventana modal para visualizar la pista generada a pantalla completa |
| `ImageLabel` | Etiqueta que permite ver la pista en nueva ventana o guardarla |
| `MainWindow` | Ventana principal que gestiona toda la aplicación |

**Características de main_1.py:**
- Selección de dificultad (Aventura, Desafío, Innovación)
- Selección de ronda (Ronda 1, Ronda 2, Ronda Final)
- Generación de pistas con reporte de piezas y puntajes
- Historial de generación con fecha y tiempo
- Soporte para guardar pistas como PNG, JPG, BMP, TIFF

### 2. **pista_creator5.py** - Motor de Generación de Pistas
El corazón del sistema encargado de generar las pistas mediante algoritmos avanzados:

#### Generación de Loops (Anillos)
- **generate_closed_loop()**: Genera loops cerrados aleatorios
- **generate_attached_closed_loop()**: Crea loops que se unen a loops existentes generando intersecciones
- Algoritmo de backtracking para asegurar la completitud de los loops

#### Verificación de Dificultad
- **verify_difficulty()**: Verifica y corrige la pista según las reglas de cada dificultad
  - **Nivel 1**: Mínimo 4 curvas de 90°, sin discontinuidades
  - **Nivel 2**: Mínimo 6 curvas, 1-2 intersecciones, 2-4 discontinuidades
  - **Nivel 3**: Mínimo 8 curvas, 2-6 intersecciones, 4 discontinuidades

#### Análisis de Direcciones
- **detect_path_segments()**: Detecta cambios de dirección en los loops
- **complete_loops()**: Completa los caminos de loops interconectados
- **analyze_intersections()**: Analiza las direcciones en intersecciones

#### Rotación de Piezas
- **rotate_image()**: Rota las imágenes de las piezas según las direcciones de conexión
- **find_valid_rotations()**: Determina la rotación correcta para intersecciones
- **pre_inter_rotate_image()**: Pre-calcula las rotaciones antes de generar la imagen final

### 3. **config_pista.yaml** - Definición de Piezas
Define las 19 piezas diferentes con sus características:

```yaml
num: 1
difficulty: 1      # Nivel de dificultad (1-3)
line: 1           # Tipo de línea (1=recta, 2=curva, 3=mixta)
continuity: 1     # Continuidad (0=discontinua, 1=continua)
intersection: 0   # Tiene intersección (0=no, 1=sí)
reference:        # Referencia de direcciones (N, S, E, O)
```

## 🛠️ Estructura del Código

```
Sigepiros-V1.2.3-descompilado/
├── main_1.py              # Interfaz gráfica de escritorio (PySide6)
├── pista_creator5.py      # Motor de generación (fuente original)
├── config_pista.yaml      # Definición de 19 piezas
├── presentacion.png       # Imagen de bienvenida
├── logo.png               # Logo Olimpiadas de Robótica Creativa
├── assets/                # Logos de MINCYT y Venezuela
├── 0.png - 18.png         # Imágenes de las piezas
├── requirements.txt       # Dependencias de escritorio
├── ejecutar.bat           # Script de ejecución
├── android_native/        # App Android nativa (Kotlin + Gradle)
│   ├── app/src/main/java/com/sigepiros/generator/
│   │   ├── MainActivity.kt    # Interfaz y reporte de puntajes
│   │   └── TrackGenerator.kt  # Generación y dibujo de la pista
│   └── gradlew / gradlew.bat
└── originales/            # Bytecode original para verificación
    ├── main_1.pyc
    └── pista_creator5.pyc
```

## 📱 App Android nativa

Además de la versión de escritorio, el repositorio incluye una **app Android nativa en Kotlin** (`android_native/`), sin Python ni Kivy:

- Genera las mismas pistas (Aventura, Desafío, Innovación) y las mismas rondas.
- Reglas equivalentes: mínimo de curvas, intersecciones y discontinuidades por dificultad.
- Reporte de fichas y cálculo de puntajes idéntico a la versión de escritorio.
- Dibujo vectorial de la pista (sin imágenes externas) y guardado como PNG en `Pictures/SIGEPIROS`.
- APK de aproximadamente **1 MB**, compilado con Gradle y el SDK de Android.

### Compilar el APK

```bash
cd android_native
./gradlew assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk
```

Requiere JDK 17+ y Android SDK (compileSdk 36).

## 🚀 Instalación

### Requisitos Previos
- Python 3.12 o superior

### Instalación paso a paso

1. **Clonar o descargar el repositorio**
```bash
git clone https://github.com/CBer35/generador-pista-sigue-lineas-siguepiros.git
cd generador-pista-sigue-lineas-siguepiros
```

2. **Instalar dependencias**
```bash
python -m pip install -r requirements.txt
```

### Ejecución

#### Método 1: desde línea de comandos
```bash
python main_1.py
```

#### Método 2: usando el script (Windows)
```bash
ejecutar.bat
```

## 🎮 Uso

1. **Seleccionar dificultad:**
   - Aventura (1): Para principiantes
   - Desafío (2): Para competidores intermedios
   - Innovación (3): Para competidores avanzados

2. **Seleccionar ronda:**
   - Ronda 1: Tablero más pequeño (3x3 - 4x4)
   - Ronda 2: Tablero mediano (5x3 - 6x6)
   - Ronda Final: Tablero grande (5x5 - 6x6)

3. **Generar pista:**
   - Presiona el botón "Generar Pista"
   - El sistema mostrará la pista en tiempo real
   - Se reportará el número de cada tipo de pieza
   - Se calculará el puntaje máximo posible

4. **Guardar la pista:**
   - Clic derecho sobre la imagen
   - Selecciona "Ver en otra ventana" o "Guardar como..."
   - Elige formato (PNG, JPG, BMP, TIFF)

## 📊 Reporte de Puntajes

El sistema calcula automáticamente el puntaje basado en las piezas:

| Tipo de Pieza | Puntos Ronda 1 | Puntos Ronda 2 |
|---------------|----------------|----------------|
| Curvas (C1) | 5 puntos | 5 puntos |
| Líneas mixtas (C2) | 10 puntos | 10 puntos |
| Intersecciones (C3) | 15 puntos | 15 puntos |
| **Intento 1** | Solo curvas y mixtas | Añade 10x curvas y 20x mixtas |
| **Intento 2** | Solo curvas y mixtas | Añade 30x intersecciones |

**Puntaje máximo Ronda Final = 2 × (curvas×5 + mixtas×10 + intersecciones×15)**

## 🔬 Verificación de Fidelidad

Este código fuente fue descompilado del ejecutable `Sigepiros-V1.2.3.exe` (PyInstaller, CPython 3.13):

- ✅ **39/39 code objects** en `pista_creator5.py` verificados byte a byte
- ✅ **24/24 code objects** en `main_1.py` con el mismo flujo de instrucciones
- ✅ Solo 4 instrucciones NOP (sin efecto) y diferencias en números de línea

## 📋 Licencia

Este proyecto es una reconstrucción del código original bajo licencia **Creative Commons Atribución/Reconocimiento-NoComercial-CompartirIgual 4.0 Internacional**.

- **Proyecto original:** https://github.com/eduroboticave/sigepiros

## 🙏 Agradecimientos

Proyecto desarrollado con el apoyo del **Ministerio de Ciencia, Tecnología e Innovación de Venezuela** (MINCYT), contribuyendo al fomento de la robótica educativa en Venezuela.

## 📧 Contacto

Para consultas, reportes de errores o colaboraciones, visite:
- **Proyecto original:** https://github.com/eduroboticave
- **MINCYT:** https://mincyt.gob.ve/

---

<div align="center">

**Desarrollado para la comunidad educativa de robótica en Venezuela**

<a href="https://es.wikipedia.org/wiki/Venezuela"><img src="assets/venezuela.png" alt="Venezuela" height="40"></a>
&nbsp;&nbsp;
<a href="https://mincyt.gob.ve/"><img src="assets/mincyt.png" alt="MINCYT" height="40"></a>

</div>
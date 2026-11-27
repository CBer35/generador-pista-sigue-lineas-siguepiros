[app]
# Nombre de la aplicación
title = SIGEPIROS
package.name = sigepiros
package.domain = org.sigepiros

# Código fuente
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,yaml,txt
source.include_patterns = assets/*,*.png,*.yaml
source.exclude_dirs = bin,build,.buildozer

# Versión
version = 1.2.3

# Requisitos de Python
requirements = python3,kivy,numpy,pillow,pyyaml

# Orientación
orientation = portrait

# Pantalla completa
fullscreen = 0

# Arquitecturas
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True
android.permissions = WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

# Versión de python-for-android (estable, Python 3.11)
p4a.branch = v2024.01.21

# API mínimo
android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_api = 24

# Icono y splash
# icon.filename = %(source.dir)s/presentacion.png
# presplash.filename = %(source.dir)s/presentacion.png

# Depuración
android.debug_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 0

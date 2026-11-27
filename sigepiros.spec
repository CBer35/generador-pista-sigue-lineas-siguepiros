# -*- mode: python ; coding: utf-8 -*-
# Archivo de especificación de PyInstaller para SIGEPIROS V1.2.3
# Genera un ejecutable único (one-file) con todos los recursos embebidos

import os

block_cipher = None

# Recursos que deben incluirse dentro del ejecutable
datas = [
    ('config_pista.yaml', '.'),
    ('presentacion.png', '.'),
]

# Añadir las 19 imágenes de piezas (0.png a 18.png)
for i in range(19):
    f = f'{i}.png'
    if os.path.exists(f):
        datas.append((f, '.'))

a = Analysis(
    ['main_1.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'pista_creator5',
        'PIL.ImageQt',
        'yaml',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Sigepiros-V1.2.3',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

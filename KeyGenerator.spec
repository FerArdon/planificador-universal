# -*- mode: python ; coding: utf-8 -*-

import os
project_path = os.path.abspath(".")

a = Analysis(
    ['key_generator.py'],
    pathex=[project_path],
    binaries=[],
    datas=[],
    hiddenimports=[
        'license_manager',
        'utils',
        'utils.local_storage',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='KeyGenerator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    icon=['assets\icon.ico'],
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

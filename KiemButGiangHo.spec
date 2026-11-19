# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec — dùng cho cả Linux lẫn Windows
# Linux  : pyinstaller KiemButGiangHo.spec
# Windows: pyinstaller KiemButGiangHo.spec   (chạy trong cmd/powershell)

import sys

a = Analysis(
    ['game.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['rich', 'rich.console', 'rich.panel', 'rich.table',
                   'rich.prompt', 'rich.rule', 'rich.text', 'rich.columns'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='KiemButGiangHo',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,          # terminal game — cần console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

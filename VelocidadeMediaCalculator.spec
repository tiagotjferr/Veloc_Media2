# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# --- Coleta automática de arquivos para lxml ---
lxml_hiddenimports = collect_submodules('lxml')
lxml_datas = collect_data_files('lxml')

# --- Coleta de dados para outras bibliotecas ---
reportlab_datas = collect_data_files('reportlab')
docx_datas = collect_data_files('docx')

a = Analysis(
    ['vehicle_speed_mc\\main.py'],
    pathex=[],
    binaries=[],
    datas=lxml_datas + reportlab_datas + docx_datas,
    hiddenimports=['html.parser'] + lxml_hiddenimports,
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
    [],
    exclude_binaries=True,
    name='VelocidadeMediaCalculator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon=None
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VelocidadeMediaCalculator'
)

# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['vehicle_speed_mc\\main.py'],
    pathex=[],
    binaries=[
        ('C:\\Users\\Tiago\\AppData\\Roaming\\Python\\Python314\\site-packages\\lxml\\etree.cp314-win_amd64.pyd', 'lxml'),
        ('C:\\Users\\Tiago\\AppData\\Roaming\\Python\\Python314\\site-packages\\lxml\\objectify.cp314-win_amd64.pyd', 'lxml'),
        ('C:\\Users\\Tiago\\AppData\\Roaming\\Python\\Python314\\site-packages\\lxml\\_elementpath.cp314-win_amd64.pyd', 'lxml')
    ],
    datas=[('C:\\Users\\Tiago\\AppData\\Roaming\\Python\\Python314\\site-packages\\reportlab', 'reportlab'), ('C:\\Users\\Tiago\\AppData\\Roaming\\Python\\Python314\\site-packages\\docx', 'docx')],
    hiddenimports=['html.parser'],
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
    name='VelocidadeMediaCalculator_debug',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

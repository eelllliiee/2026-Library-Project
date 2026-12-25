
# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

PROJECT_DIR = Path(SPECPATH)

APP_NAME = "LibApp"
BUNDLE_ID = "com.ellie.libapp"


DATABASE_TEMPLATE = None

datas = []

a = Analysis(
    [str(PROJECT_DIR / "UI/ui_main.py")],
    pathex=[str(PROJECT_DIR)],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "unittest",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

app = BUNDLE(
    exe,
    a.binaries,
    a.datas,
    name=f"{APP_NAME}.app",
    bundle_identifier=BUNDLE_ID,
    version="1.0.0",
    info_plist={
        "NSHighResolutionCapable": True,
        "LSMinimumSystemVersion": "12.0",
    },
)



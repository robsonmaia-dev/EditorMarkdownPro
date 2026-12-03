# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyInstaller.utils.hooks import collect_submodules

icone_caminho = os.path.join("frontend", "assets", "icone-robsonmaia.ico")
icone_executavel = (
    icone_caminho
    if sys.platform.startswith("win") and os.path.isfile(icone_caminho)
    else None
)

hiddenimports = (
    collect_submodules("pygments")
    + collect_submodules("markdown_it")
    + collect_submodules("mdit_py_plugins")
    + collect_submodules("uvicorn")
    + collect_submodules("fastapi")
    + collect_submodules("pydantic")
    + ["bs4", "markdownify", "docx"]
)

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[("frontend", "frontend")],
    hiddenimports=hiddenimports,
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
    name="EditorMarkdownPro",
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
    icon=icone_executavel,
)
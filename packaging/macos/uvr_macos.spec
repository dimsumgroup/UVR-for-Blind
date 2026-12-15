# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for building 'UVR for Blind.app' on macOS (Apple Silicon)."""
from __future__ import annotations

import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_dynamic_libs, collect_submodules

ROOT = Path(SPECPATH).resolve().parents[1]
BIN_STAGE = ROOT / "packaging" / "macos" / "bin"
ICON_PATH = ROOT / "packaging" / "macos" / "app_icon.icns"

datas = [
    (str(ROOT / "uvr6" / "ui" / "resources"), "uvr6/ui/resources"),
    (str(ROOT / "uvr6" / "ui" / "translations"), "uvr6/ui/translations"),
    (str(ROOT / "uvr6" / "archs" / "vr_network" / "modelparams"), "uvr6/archs/vr_network/modelparams"),
    (str(ROOT / "uvr6" / "data"), "uvr6/data"),
]
binaries = []
hiddenimports = collect_submodules("uvr6")

# Collect data files and native shared libraries for audio/ML dependencies
for pkg in ("soundfile", "samplerate", "soxr", "resampy", "librosa", "onnxruntime", "matchering", "spafe", "ml_collections"):
    try:
        pkg_datas, pkg_bins, pkg_hidden = collect_all(pkg)
        datas += pkg_datas
        binaries += pkg_bins
        hiddenimports += pkg_hidden
    except Exception:
        pass

for pkg in ("torchaudio",):
    try:
        binaries += collect_dynamic_libs(pkg)
        datas += collect_data_files(pkg)
    except Exception:
        pass

# Bundle staged CLI binaries (ffmpeg, ffprobe, rubberband, signalsmith_stretch) and their dylibs
# into Contents/Resources so uvr6.platform.find_binary() locates them without Homebrew installed.
if BIN_STAGE.is_dir():
    for entry in sorted(BIN_STAGE.rglob("*")):
        if entry.is_file():
            rel_parent = entry.relative_to(BIN_STAGE).parent
            dest = "." if str(rel_parent) == "." else str(rel_parent)
            datas.append((str(entry), dest))

excludes = [
    "tkinter",
    "_tkinter",
    "matplotlib",
    "PySide6.QtWebEngine",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineQuick",
    "PySide6.QtPdf",
    "PySide6.QtPdfWidgets",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DRender",
    "PySide6.Qt3DInput",
    "PySide6.Qt3DLogic",
    "PySide6.Qt3DExtras",
    "PySide6.Qt3DAnimation",
    "PySide6.QtCharts",
    "PySide6.QtGraphs",
    "PySide6.QtBluetooth",
    "PySide6.QtDesigner",
    "PySide6.QtLocation",
    "PySide6.QtPositioning",
    "PySide6.QtSensors",
    "PySide6.QtSerialPort",
    "PySide6.QtSql",
    "PySide6.QtTest",
    "PySide6.QtWebSockets",
    "PySide6.QtXml",
]

a = Analysis(
    [str(ROOT / "run_uvr6.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="UVR for Blind",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=os.environ.get("UVR_MACOS_ARCH") or None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="UVR for Blind",
)

app = BUNDLE(
    coll,
    name="UVR for Blind.app",
    icon=str(ICON_PATH) if ICON_PATH.is_file() else None,
    bundle_identifier="org.dimsumgroup.uvr-for-blind",
    info_plist={
        "CFBundleName": "UVR for Blind",
        "CFBundleDisplayName": "UVR for Blind",
        "CFBundleShortVersionString": "6.0.0-a11y",
        "CFBundleVersion": "6.0.0",
        "LSMinimumSystemVersion": "12.0",
        "NSHighResolutionCapable": True,
        "NSSupportsAutomaticGraphicsSwitching": True,
        "NSRequiresAquaSystemAppearance": False,
    },
)

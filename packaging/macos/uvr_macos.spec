# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for UVR for Blind (macOS Accessible Web UI — zero PySide6)."""
from __future__ import annotations

import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules

REPO_ROOT = Path(SPECPATH).resolve().parent.parent
BIN_DIR = Path(SPECPATH).resolve() / "bin"
ICON_FILE = Path(SPECPATH).resolve() / "uvr_for_blind.icns"

# Collect uvr6 submodules while completely excluding the legacy Qt UI (uvr6.ui)
hiddenimports = [
    m
    for m in collect_submodules("uvr6")
    if m != "uvr6.ui" and not m.startswith("uvr6.ui.")
]
for pkg in (
    "soundfile",
    "soxr",
    "samplerate",
    "resampy",
    "librosa",
    "scipy",
    "onnxruntime",
    "ml_collections",
    "einops",
    "rotary_embedding_torch",
    "julius",
    "spafe",
    "matchering",
    "certifi",
    "objc",
    "Foundation",
    "AppKit",
):
    try:
        hiddenimports.extend(collect_submodules(pkg))
    except Exception:
        pass

datas = [
    (str(REPO_ROOT / "uvr6" / "web" / "static"), "uvr6/web/static"),
    (str(REPO_ROOT / "uvr6" / "data"), "uvr6/data"),
    (str(REPO_ROOT / "uvr6" / "archs" / "vr_network" / "modelparams"), "uvr6/archs/vr_network/modelparams"),
]
for pkg in ("librosa", "resampy", "certifi", "samplerate", "soundfile"):
    try:
        datas.extend(collect_data_files(pkg))
    except Exception:
        pass

binaries = []
for pkg in ("soundfile", "samplerate", "soxr", "onnxruntime"):
    try:
        binaries.extend(collect_dynamic_libs(pkg))
    except Exception:
        pass

# Bundle staged standalone CLI tools (ffmpeg, ffprobe, rubberband) right into Contents/Frameworks/
# where uvr6.platform.find_binary() checks first.
if BIN_DIR.is_dir():
    for entry in sorted(BIN_DIR.iterdir()):
        if entry.is_file() and not entry.name.startswith("."):
            binaries.append((str(entry), "."))

excludes = [
    "PySide6",
    "shiboken6",
    "PyQt5",
    "PyQt6",
    "uvr6.ui",
    "tkinter",
    "_tkinter",
    "matplotlib",
    "IPython",
    "pytest",
]

target_arch = os.environ.get("UVR_MACOS_ARCH") or None

a = Analysis(
    [str(REPO_ROOT / "run_uvr6.py")],
    pathex=[str(REPO_ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=sorted(set(hiddenimports)),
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
    target_arch=target_arch,
    icon=str(ICON_FILE) if ICON_FILE.is_file() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name="UVR for Blind",
)

app = BUNDLE(
    coll,
    name="UVR for Blind.app",
    icon=str(ICON_FILE) if ICON_FILE.is_file() else None,
    bundle_identifier="org.dimsumgroup.uvr-for-blind",
    info_plist={
        "CFBundleName": "UVR for Blind",
        "CFBundleDisplayName": "UVR for Blind",
        "CFBundleShortVersionString": "6.0.0",
        "CFBundleVersion": "6.0.0",
        "NSHighResolutionCapable": True,
        "LSMinimumSystemVersion": "12.0",
        "LSUIElement": True,
        "NSAppleEventsUsageDescription": (
            "UVR for Blind uses Apple Events to open the native macOS Finder file and folder picker."
        ),
    },
)

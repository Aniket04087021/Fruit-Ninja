# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Fruit Cutter (Windows onedir build)."""

from __future__ import annotations

from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_dynamic_libs

project_root = Path(SPECPATH).resolve()

mediapipe_datas, mediapipe_binaries, mediapipe_hiddenimports = collect_all("mediapipe")
cv2_datas, cv2_binaries, cv2_hiddenimports = collect_all("cv2")
pygame_datas, pygame_binaries, pygame_hiddenimports = collect_all("pygame")

datas = [
    (str(project_root / "assets"), "assets"),
    *mediapipe_datas,
    *cv2_datas,
    *pygame_datas,
]

binaries = [
    *mediapipe_binaries,
    *cv2_binaries,
    *pygame_binaries,
    *collect_dynamic_libs("mediapipe"),
]

hiddenimports = sorted(
    set(
        mediapipe_hiddenimports
        + cv2_hiddenimports
        + pygame_hiddenimports
        + [
            "numpy",
            "pygame",
            "cv2",
            "mediapipe",
            "google.protobuf",
            "flatbuffers",
        ]
    )
)

a = Analysis(
    [str(project_root / "main.py")],
    pathex=[str(project_root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "scipy",
        "IPython",
        "notebook",
        "pytest",
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="FruitCutter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="FruitCutter",
)

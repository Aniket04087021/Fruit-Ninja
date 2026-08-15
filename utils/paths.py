from __future__ import annotations

import sys
from pathlib import Path


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def app_dir() -> Path:
    """Writable directory next to the exe (or project root in dev)."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def resource_dir() -> Path:
    """Read-only bundled resources (PyInstaller extract dir or project root)."""
    if is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return app_dir()
    return Path(__file__).resolve().parent.parent


def resource_path(*parts: str) -> Path:
    return resource_dir().joinpath(*parts)


def writable_path(*parts: str) -> Path:
    path = app_dir().joinpath(*parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

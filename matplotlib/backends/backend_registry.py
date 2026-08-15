"""Backend registry stub for the matplotlib compatibility shim."""

from __future__ import annotations


def list_all() -> list[str]:
    return ["Agg"]


def _backend_module_name(backend: str) -> str:
    if backend.lower() == "agg":
        return "matplotlib.backends.backend_agg"
    raise KeyError(backend)

"""Minimal matplotlib stub for MediaPipe runtime imports.

This project does not use plotting directly, but MediaPipe's drawing helpers
import ``matplotlib.pyplot`` during package initialization.
"""

from __future__ import annotations

from pathlib import Path

from . import pyplot

__all__ = ["pyplot"]
__version__ = "0.0-stub"
rcParams = {"backend": "Agg"}


def get_data_path() -> str:
    return str(Path(__file__).resolve().with_name("mpl-data"))

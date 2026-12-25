"""개발 환경 / PyInstaller exe 공통 경로."""

from __future__ import annotations

import sys
from pathlib import Path


def get_project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[2]


ASSETS_ROOT = get_project_root() / "assets"

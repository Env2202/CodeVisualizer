"""Utility helpers for CodeVisualizer."""

from __future__ import annotations

from pathlib import Path


def ensure_directory(path: Path) -> None:
    """Create *path* and its parents if they do not already exist."""
    path.mkdir(parents=True, exist_ok=True)


"""Leaf utility for atomic file writes and streaming SHA-256 digests (zero cross-module imports)."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import numpy as np
import pandas as pd


def atomic_write_bytes(dest: Path, data: bytes) -> Path:
    """Atomically write raw bytes via temporary sibling file and os.replace."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    try:
        with tmp.open("wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, dest)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)
    return dest


def atomic_write_text(dest: Path, text: str, encoding: str = "utf-8") -> Path:
    """Atomically write UTF-8 text via temp file swap."""
    return atomic_write_bytes(dest, text.encode(encoding))


def atomic_write_parquet(df: pd.DataFrame, dest: Path) -> Path:
    """Atomically write DataFrame Parquet artifact."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    try:
        df.to_parquet(tmp, index=False)
        os.replace(tmp, dest)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)
    return dest


def atomic_write_csv(df: pd.DataFrame, dest: Path) -> Path:
    """Atomically write DataFrame CSV artifact cleanly without index."""
    return atomic_write_text(dest, df.to_csv(index=False))


def atomic_write_npz(tensors: dict[str, np.ndarray], dest: Path) -> Path:
    """Atomically write compressed NumPy NPZ archive via temporary sibling file."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    try:
        with tmp.open("wb") as handle:
            np.savez_compressed(handle, **tensors)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, dest)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)
    return dest


def sha256_file(path: Path) -> str:
    """Return hex SHA-256 of a persisted file."""
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

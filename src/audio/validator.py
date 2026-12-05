"""Audio file integrity and decoding validator using SoundFile and Librosa."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import soundfile as sf


@dataclass(frozen=True)
class AudioValidationResult:
    """Structured validation outcome for a single audio file."""

    path: str
    exists: bool
    size_bytes: int
    sha256: str
    sha256_match: bool | None
    soundfile_ok: bool
    librosa_ok: bool
    sample_rate_native: int | None
    channels_native: int | None
    duration_seconds: float | None
    has_nan_or_inf: bool
    is_clipped_or_truncated: bool
    status: str
    error: str


def _compute_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_audio_file(
    audio_path: Path,
    expected_sha256: str | None = None,
    expected_duration: float | None = None,
    duration_tolerance_s: float = 2.0,
    target_sr: int = 22050,
    min_duration_s: float = 1.0,
) -> AudioValidationResult:
    """Validate audio existence, checksum, SoundFile metadata, and Librosa waveform decoding."""
    if not audio_path.is_file():
        return AudioValidationResult(
            path=str(audio_path),
            exists=False,
            size_bytes=0,
            sha256="",
            sha256_match=False if expected_sha256 else None,
            soundfile_ok=False,
            librosa_ok=False,
            sample_rate_native=None,
            channels_native=None,
            duration_seconds=None,
            has_nan_or_inf=False,
            is_clipped_or_truncated=False,
            status="FAIL_MISSING",
            error="Audio file does not exist",
        )

    if expected_sha256 is not None:
        expected_sha256 = expected_sha256.strip().lower()
        if len(expected_sha256) != 64 or any(ch not in "0123456789abcdef" for ch in expected_sha256):
            raise ValueError("expected_sha256 must be a 64-character hexadecimal SHA-256 digest")

    size_bytes = audio_path.stat().st_size
    if size_bytes == 0:
        return AudioValidationResult(
            path=str(audio_path),
            exists=True,
            size_bytes=0,
            sha256="",
            sha256_match=False if expected_sha256 else None,
            soundfile_ok=False,
            librosa_ok=False,
            sample_rate_native=None,
            channels_native=None,
            duration_seconds=None,
            has_nan_or_inf=False,
            is_clipped_or_truncated=False,
            status="FAIL_EMPTY",
            error="Audio file is zero bytes",
        )

    actual_sha = _compute_sha256(audio_path)
    sha_match = (actual_sha.lower() == expected_sha256) if expected_sha256 else None

    sf_ok = False
    native_sr: int | None = None
    channels: int | None = None
    duration_s: float | None = None
    try:
        info = sf.info(str(audio_path))
        native_sr = int(info.samplerate)
        channels = int(info.channels)
        duration_s = float(info.duration)
        sf_ok = native_sr > 0 and channels > 0 and duration_s > 0
    except Exception as exc:
        return AudioValidationResult(
            path=str(audio_path),
            exists=True,
            size_bytes=size_bytes,
            sha256=actual_sha,
            sha256_match=sha_match,
            soundfile_ok=False,
            librosa_ok=False,
            sample_rate_native=None,
            channels_native=None,
            duration_seconds=None,
            has_nan_or_inf=False,
            is_clipped_or_truncated=False,
            status="FAIL_SOUNDFILE_DECODE",
            error=f"SoundFile failed: {exc!r}",
        )

    lib_ok = False
    has_bad_floats = False
    truncated = False
    try:
        y, sr = librosa.load(str(audio_path), sr=target_sr, mono=True)
        if y.size == 0 or sr <= 0:
            raise ValueError("Decoded waveform is empty")
        has_bad_floats = bool(not np.all(np.isfinite(y)))
        decoded_dur = float(y.size) / float(sr)
        if decoded_dur < min_duration_s:
            truncated = True
        if expected_duration is not None and abs(decoded_dur - expected_duration) > duration_tolerance_s:
            truncated = True
        lib_ok = not has_bad_floats and not truncated
    except Exception as exc:
        return AudioValidationResult(
            path=str(audio_path),
            exists=True,
            size_bytes=size_bytes,
            sha256=actual_sha,
            sha256_match=sha_match,
            soundfile_ok=sf_ok,
            librosa_ok=False,
            sample_rate_native=native_sr,
            channels_native=channels,
            duration_seconds=duration_s,
            has_nan_or_inf=has_bad_floats,
            is_clipped_or_truncated=truncated,
            status="FAIL_LIBROSA_DECODE",
            error=f"Librosa failed: {exc!r}",
        )

    if sha_match is False:
        status = "FAIL_CHECKSUM"
        err = "SHA-256 mismatch"
    elif has_bad_floats:
        status = "FAIL_NAN_INF"
        err = "Decoded signal contains NaN or Inf"
    elif truncated:
        status = "FAIL_TRUNCATED"
        err = "Decoded duration shorter than threshold or differs from metadata"
    else:
        status = "PASS"
        err = ""

    return AudioValidationResult(
        path=str(audio_path),
        exists=True,
        size_bytes=size_bytes,
        sha256=actual_sha,
        sha256_match=sha_match,
        soundfile_ok=sf_ok,
        librosa_ok=lib_ok,
        sample_rate_native=native_sr,
        channels_native=channels,
        duration_seconds=duration_s,
        has_nan_or_inf=has_bad_floats,
        is_clipped_or_truncated=truncated,
        status=status,
        error=err,
    )


def summarize_audio_validation(results: list[AudioValidationResult]) -> dict[str, Any]:
    """Aggregate summary counts across validated audio files."""
    counts: dict[str, int] = {}
    for res in results:
        counts[res.status] = counts.get(res.status, 0) + 1
    return {
        "total_checked": len(results),
        "status_counts": counts,
        "total_bytes": sum(r.size_bytes for r in results),
    }

"""Audio file integrity and bounded decoding validator using SoundFile and Librosa."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import soundfile as sf

MAX_AUDIO_FILE_BYTES = 50 * 1024 * 1024
MAX_AUDIO_DURATION_SECONDS = 600.0
MAX_NATIVE_SAMPLE_RATE_HZ = 192000
MAX_AUDIO_CHANNELS = 8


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


def _failure(
    audio_path: Path, *, exists: bool, status: str, error: str,
    size_bytes: int = 0, sha256: str = "", sha256_match: bool | None = None,
    sample_rate: int | None = None, channels: int | None = None,
    duration: float | None = None, soundfile_ok: bool = False,
) -> AudioValidationResult:
    return AudioValidationResult(
        path=str(audio_path), exists=exists, size_bytes=size_bytes, sha256=sha256,
        sha256_match=sha256_match, soundfile_ok=soundfile_ok, librosa_ok=False,
        sample_rate_native=sample_rate, channels_native=channels,
        duration_seconds=duration, has_nan_or_inf=False,
        is_clipped_or_truncated=False, status=status, error=error,
    )


def validate_audio_file(
    audio_path: Path, expected_sha256: str | None = None,
    expected_duration: float | None = None, duration_tolerance_s: float = 2.0,
    target_sr: int = 22050, min_duration_s: float = 1.0,
    max_duration_s: float = MAX_AUDIO_DURATION_SECONDS,
    max_file_bytes: int = MAX_AUDIO_FILE_BYTES,
) -> AudioValidationResult:
    """Validate bounded container metadata and checksum before capped waveform decoding."""
    if not audio_path.is_file():
        return _failure(audio_path, exists=False, status="FAIL_MISSING", error="Audio file does not exist")

    size_bytes = audio_path.stat().st_size
    if size_bytes == 0:
        return _failure(audio_path, exists=True, size_bytes=0, status="FAIL_EMPTY", error="Audio file is zero bytes")
    if size_bytes > max_file_bytes:
        return _failure(audio_path, exists=True, size_bytes=size_bytes, status="FAIL_TOO_LARGE", error="Audio file exceeds configured size limit")

    try:
        info = sf.info(str(audio_path))
        native_sr, channels, duration_s = int(info.samplerate), int(info.channels), float(info.duration)
        sf_ok = native_sr > 0 and channels > 0 and np.isfinite(duration_s) and duration_s > 0
    except Exception:
        return _failure(audio_path, exists=True, size_bytes=size_bytes, status="FAIL_SOUNDFILE_DECODE", error="Audio container metadata could not be read")
    if not sf_ok:
        return _failure(audio_path, exists=True, size_bytes=size_bytes, status="FAIL_SOUNDFILE_DECODE", error="Audio metadata is invalid")
    common = dict(size_bytes=size_bytes, sample_rate=native_sr, channels=channels, duration=duration_s, soundfile_ok=True)
    if native_sr > MAX_NATIVE_SAMPLE_RATE_HZ:
        return _failure(audio_path, exists=True, status="FAIL_SAMPLE_RATE", error="Native sample rate exceeds supported limit", **common)
    if channels > MAX_AUDIO_CHANNELS:
        return _failure(audio_path, exists=True, status="FAIL_CHANNELS", error="Audio channel count exceeds supported limit", **common)
    if duration_s > max_duration_s:
        return _failure(audio_path, exists=True, status="FAIL_DURATION", error="Audio duration exceeds configured limit", **common)

    actual_sha = _compute_sha256(audio_path)
    sha_match = (actual_sha == expected_sha256) if expected_sha256 else None
    if sha_match is False:
        return _failure(audio_path, exists=True, status="FAIL_CHECKSUM", error="SHA-256 mismatch", sha256=actual_sha, sha256_match=False, **common)

    try:
        y, sr = librosa.load(str(audio_path), sr=target_sr, mono=True, duration=max_duration_s + 1.0)
        if y.size == 0 or sr <= 0:
            raise ValueError("Decoded waveform is empty")
        has_bad_floats = bool(not np.all(np.isfinite(y)))
        decoded_dur = float(y.size) / float(sr)
        if decoded_dur > max_duration_s:
            return _failure(audio_path, exists=True, status="FAIL_DURATION", error="Decoded audio exceeds configured duration limit", sha256=actual_sha, sha256_match=sha_match, **common)
        truncated = decoded_dur < min_duration_s
        if expected_duration is not None and abs(decoded_dur - expected_duration) > duration_tolerance_s:
            truncated = True
        lib_ok = not has_bad_floats and not truncated
    except Exception:
        return _failure(audio_path, exists=True, status="FAIL_LIBROSA_DECODE", error="Audio waveform could not be decoded safely", sha256=actual_sha, sha256_match=sha_match, **common)

    if has_bad_floats:
        status, err = "FAIL_NAN_INF", "Decoded signal contains NaN or Inf"
    elif truncated:
        status, err = "FAIL_TRUNCATED", "Decoded duration is shorter than the minimum or differs from metadata"
    else:
        status, err = "PASS", ""
    return AudioValidationResult(
        path=str(audio_path), exists=True, size_bytes=size_bytes, sha256=actual_sha,
        sha256_match=sha_match, soundfile_ok=True, librosa_ok=lib_ok,
        sample_rate_native=native_sr, channels_native=channels, duration_seconds=duration_s,
        has_nan_or_inf=has_bad_floats, is_clipped_or_truncated=truncated, status=status, error=err,
    )


def summarize_audio_validation(results: list[AudioValidationResult]) -> dict[str, Any]:
    """Aggregate summary counts across validated audio files."""
    counts: dict[str, int] = {}
    for res in results:
        counts[res.status] = counts.get(res.status, 0) + 1
    return {"total_checked": len(results), "status_counts": counts, "total_bytes": sum(r.size_bytes for r in results)}

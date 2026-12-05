"""Deterministic batch audio feature extraction, Mel-spectrogram caching, and error auditing."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import pandas as pd
import soundfile as sf

from src.audio.validator import _compute_sha256
from src.config import PROJECT_ROOT
from src.feature_extraction.extractor import (
    FEATURE_NAMES,
    extract_features_from_waveform,
    select_deterministic_window,
)

logger = logging.getLogger(__name__)

CACHE_SCHEMA_VERSION = "musicscope_fe_v2_65f_mel64"


def compute_tempo_reliability(
    y: np.ndarray,
    sr: int = 22050,
    hop_length: int = 512,
    window_seconds: float = 30.0,
) -> tuple[bool, float]:
    """Assess whether beat-tracked tempo estimate is valid and rhythmically stable."""
    win = select_deterministic_window(y, sr=sr, max_seconds=window_seconds)
    if win.size < sr:
        return False, 0.0
    onset_env = librosa.onset.onset_strength(y=win, sr=sr, hop_length=hop_length)
    if float(np.max(onset_env)) <= 1e-6:
        return False, 0.0
    tempo_arr, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=hop_length)
    tempo_val = float(np.asarray(tempo_arr).reshape(-1)[0])
    if not (30.0 <= tempo_val <= 240.0) or len(beat_frames) < 4:
        return False, 0.0
    ibi = np.diff(librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop_length))
    if ibi.size < 2 or float(np.mean(ibi)) <= 1e-6:
        return False, 0.0
    cv = float(np.std(ibi) / np.mean(ibi))
    stability = float(np.clip(1.0 - min(cv, 1.0), 0.0, 1.0))
    return cv <= 0.35, round(stability, 4)


def compute_log_mel_spectrogram(
    y: np.ndarray,
    sr: int = 22050,
    n_mels: int = 64,
    n_fft: int = 2048,
    hop_length: int = 512,
    window_seconds: float = 30.0,
    target_frames: int = 128,
) -> np.ndarray:
    """Extract fixed-shape float16 log-Mel spectrogram (n_mels, target_frames) via bilinear resize/pool."""
    win = select_deterministic_window(y, sr=sr, max_seconds=window_seconds)
    mel = librosa.feature.melspectrogram(
        y=win,
        sr=sr,
        n_mels=n_mels,
        n_fft=n_fft,
        hop_length=hop_length,
        power=2.0,
    )
    log_mel = librosa.power_to_db(mel, ref=np.max).astype(np.float32)
    cur_frames = log_mel.shape[1]
    if cur_frames == target_frames:
        resized = log_mel
    elif cur_frames > target_frames:
        edges = np.linspace(0, cur_frames, num=target_frames + 1, dtype=int)
        resized = np.stack(
            [log_mel[:, edges[i] : max(edges[i] + 1, edges[i + 1])].mean(axis=1) for i in range(target_frames)],
            axis=1,
        )
    else:
        resized = np.pad(log_mel, ((0, 0), (0, target_frames - cur_frames)), mode="constant", constant_values=float(np.min(log_mel)))
    return resized.astype(np.float16)


def get_dataset_cache_dir(dataset_id: str, cache_root: Path | None = None) -> Path:
    """Return canonical cache directory for extracted features & spectrograms of a dataset."""
    root = cache_root if cache_root is not None else (PROJECT_ROOT / "data" / "processed" / "cache")
    return root / dataset_id


def inspect_feature_cache_status(dataset_id: str, cache_root: Path | None = None) -> dict[str, Any]:
    """Read honest cache extraction status JSON for UI & benchmark checks."""
    cache_dir = get_dataset_cache_dir(dataset_id, cache_root=cache_root)
    status_path = cache_dir / "extraction_status.json"
    feat_path = cache_dir / "features.parquet"
    mel_path = cache_dir / "mel_spectrograms.npz"
    if not status_path.is_file() or not feat_path.is_file():
        return {
            "dataset_id": dataset_id,
            "cache_available": False,
            "status": "NOT_EXTRACTED",
            "extracted_count": 0,
            "failed_count": 0,
            "mel_cached": mel_path.is_file(),
            "cache_dir": str(cache_dir),
        }
    try:
        payload = json.loads(status_path.read_text(encoding="utf-8"))
        payload["cache_available"] = True
        payload["mel_cached"] = mel_path.is_file()
        return payload
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "dataset_id": dataset_id,
            "cache_available": False,
            "status": "CACHE_CORRUPT",
            "error": repr(exc),
            "cache_dir": str(cache_dir),
        }


def _validate_and_load_waveform(
    audio_path: Path,
    target_sr: int,
    min_duration_s: float,
) -> tuple[bool, str, str, dict[str, Any], np.ndarray | None, int]:
    """Single-pass integrity validation and waveform decode avoiding redundant I/O."""
    if not audio_path.is_file():
        return False, "FAIL_MISSING", "Audio file does not exist", {}, None, 0
    size_bytes = audio_path.stat().st_size
    if size_bytes == 0:
        return False, "FAIL_EMPTY", "Audio file is zero bytes", {}, None, 0
    sha256 = _compute_sha256(audio_path)
    try:
        info = sf.info(str(audio_path))
        native_sr = int(info.samplerate)
        channels = int(info.channels)
        duration_s = float(info.duration)
        if native_sr <= 0 or channels <= 0 or duration_s <= 0:
            raise ValueError("Invalid native audio header metadata")
    except Exception as exc:
        return False, "FAIL_SOUNDFILE_DECODE", f"SoundFile failed: {exc!r}", {}, None, 0

    try:
        y, sr = librosa.load(str(audio_path), sr=target_sr, mono=True)
        if y.size == 0 or sr <= 0:
            raise ValueError("Decoded waveform is empty")
        if not np.all(np.isfinite(y)):
            return False, "FAIL_NAN_INF", "Decoded signal contains NaN or Inf", {}, None, 0
        decoded_dur = float(y.size) / float(sr)
        if decoded_dur < min_duration_s:
            return False, "FAIL_TRUNCATED", "Decoded duration shorter than threshold", {}, None, 0
    except Exception as exc:
        return False, "FAIL_LIBROSA_DECODE", f"Librosa failed: {exc!r}", {}, None, 0

    meta = {
        "sha256": sha256,
        "size_bytes": size_bytes,
        "sample_rate_native": native_sr,
        "duration_seconds": duration_s,
    }
    return True, "PASS", "", meta, y, sr


def _extract_single_track_payload(
    task: tuple[dict[str, Any], str, int, float, float, bool, int, int],
) -> tuple[bool, dict[str, Any], np.ndarray | None]:
    """Top-level picklable worker helper extracting 65 features + optional Mel tensor for one track."""
    rec, dataset_id, target_sr, min_duration_s, window_seconds, extract_mel, n_mels, target_mel_frames = task
    tid = str(rec["track_id"])
    audio_path = Path(str(rec["audio_path"]))

    ok, val_status, val_err, val_meta, y, sr = _validate_and_load_waveform(
        audio_path,
        target_sr=target_sr,
        min_duration_s=min_duration_s,
    )
    if not ok or y is None:
        return (
            False,
            {
                "track_id": tid,
                "dataset_id": dataset_id,
                "audio_path": str(audio_path),
                "status": val_status,
                "error": val_err,
            },
            None,
        )

    try:
        y_win = select_deterministic_window(y, sr=sr, max_seconds=window_seconds)
        feats = extract_features_from_waveform(y_win, sr=sr)
        if not all(np.isfinite(float(feats[k])) for k in FEATURE_NAMES):
            raise ValueError("Extracted features contain NaN or Inf")
        tempo_ok, tempo_stab = compute_tempo_reliability(y_win, sr=sr, window_seconds=window_seconds)
        mel_tensor = (
            compute_log_mel_spectrogram(
                y_win,
                sr=sr,
                n_mels=n_mels,
                window_seconds=window_seconds,
                target_frames=target_mel_frames,
            )
            if extract_mel
            else None
        )
    except Exception as exc:
        return (
            False,
            {
                "track_id": tid,
                "dataset_id": dataset_id,
                "audio_path": str(audio_path),
                "status": "FAIL_FEATURE_EXTRACTION",
                "error": repr(exc),
            },
            None,
        )

    out_row: dict[str, Any] = {
        "track_id": tid,
        "dataset_id": dataset_id,
        "artist_id": str(rec.get("artist_id", "")),
        "artist_name": str(rec.get("artist_name", "")),
        "title": str(rec.get("title", "")),
        "audio_path": str(audio_path),
        "audio_sha256": val_meta["sha256"],
        "audio_size_bytes": val_meta["size_bytes"],
        "native_sample_rate_hz": int(val_meta["sample_rate_native"] or sr),
        "target_sample_rate_hz": int(sr),
        "duration_seconds": float(val_meta["duration_seconds"] or len(y) / sr),
        "task_type": str(rec.get("task_type", "")),
        "taxonomy_name": str(rec.get("taxonomy_name", "")),
        "target_labels": str(rec.get("target_labels", "")),
        "primary_label": str(rec.get("primary_label", "")),
        "split": str(rec.get("split", "unassigned")),
        "license_info": str(rec.get("license_info", "")),
        "tempo_reliable": bool(tempo_ok),
        "tempo_stability_score": float(tempo_stab),
        "cache_schema_version": CACHE_SCHEMA_VERSION,
    }
    for fname in FEATURE_NAMES:
        out_row[fname] = float(feats[fname])
    return True, out_row, mel_tensor


def extract_and_cache_dataset_features(
    dataset_id: str,
    catalog_df: pd.DataFrame,
    cache_root: Path | None = None,
    target_sr: int = 22050,
    min_duration_s: float = 1.0,
    window_seconds: float = 30.0,
    extract_mel: bool = True,
    n_mels: int = 64,
    target_mel_frames: int = 128,
    max_tracks: int | None = None,
    force_recompute: bool = False,
    n_workers: int = 1,
) -> dict[str, Any]:
    """Extract 65 Librosa features + optional log-Mel spectrograms with caching & strict error logging."""
    cache_dir = get_dataset_cache_dir(dataset_id, cache_root=cache_root)
    cache_dir.mkdir(parents=True, exist_ok=True)
    features_parquet = cache_dir / "features.parquet"
    failed_csv = cache_dir / "failed_tracks.csv"
    mel_npz = cache_dir / "mel_spectrograms.npz"
    status_json = cache_dir / "extraction_status.json"

    work = catalog_df.copy()
    if "audio_path" not in work.columns:
        raise ValueError("catalog_df must include 'audio_path' column")
    work = work[work["audio_path"].notna() & (work["audio_path"].astype(str) != "")].copy()
    if max_tracks is not None:
        work = work.head(max_tracks).copy()

    existing_by_tid: dict[str, dict[str, Any]] = {}
    existing_mel: dict[str, np.ndarray] = {}
    if not force_recompute and features_parquet.is_file():
        try:
            prev_df = pd.read_parquet(features_parquet)
            if "track_id" in prev_df.columns and "cache_schema_version" in prev_df.columns:
                valid_prev = prev_df[prev_df["cache_schema_version"] == CACHE_SCHEMA_VERSION]
                for rec in valid_prev.to_dict(orient="records"):
                    existing_by_tid[str(rec["track_id"])] = rec
            if extract_mel and mel_npz.is_file():
                with np.load(mel_npz) as npz:
                    for k in npz.files:
                        existing_mel[str(k)] = npz[k]
        except Exception as exc:
            logger.warning("Ignoring stale/unreadable feature cache for %s: %r", dataset_id, exc)

    rows: list[dict[str, Any]] = []
    failed_rows: list[dict[str, Any]] = []
    mel_tensors: dict[str, np.ndarray] = {}
    pending_tasks: list[tuple[dict[str, Any], str, int, float, float, bool, int, int]] = []
    cache_hits = 0

    for rec in work.to_dict(orient="records"):
        tid = str(rec["track_id"])
        audio_path = Path(str(rec["audio_path"]))

        cached_rec = existing_by_tid.get(tid)
        if (
            cached_rec is not None
            and audio_path.is_file()
            and int(cached_rec.get("audio_size_bytes", -1)) == audio_path.stat().st_size
            and (not extract_mel or tid in existing_mel)
        ):
            rows.append(cached_rec)
            if extract_mel and tid in existing_mel:
                mel_tensors[tid] = existing_mel[tid]
            cache_hits += 1
            continue

        pending_tasks.append(
            (rec, dataset_id, target_sr, min_duration_s, window_seconds, extract_mel, n_mels, target_mel_frames)
        )

    if pending_tasks:
        if n_workers > 1 and len(pending_tasks) >= 4:
            with ProcessPoolExecutor(max_workers=n_workers) as pool:
                results_iter = pool.map(_extract_single_track_payload, pending_tasks, chunksize=8)
                results = list(results_iter)
        else:
            results = [_extract_single_track_payload(t) for t in pending_tasks]

        for ok_item, payload, mel_arr in results:
            if ok_item:
                rows.append(payload)
                if extract_mel and mel_arr is not None:
                    mel_tensors[str(payload["track_id"])] = mel_arr
            else:
                failed_rows.append(payload)

    df_features = pd.DataFrame(rows)
    df_failed = pd.DataFrame(
        failed_rows,
        columns=["track_id", "dataset_id", "audio_path", "status", "error"],
    )

    if not df_features.empty:
        df_features.to_parquet(features_parquet, index=False)
    elif features_parquet.is_file() and force_recompute:
        features_parquet.unlink()

    df_failed.to_csv(failed_csv, index=False)

    if extract_mel and mel_tensors:
        np.savez_compressed(mel_npz, **mel_tensors)

    status_payload = {
        "dataset_id": dataset_id,
        "status": "VERIFIED" if len(df_features) > 0 else ("FAILED_ALL" if len(df_failed) > 0 else "NO_AUDIO_INPUT"),
        "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
        "cache_schema_version": CACHE_SCHEMA_VERSION,
        "target_sample_rate_hz": int(target_sr),
        "input_candidates": int(len(work)),
        "extracted_count": int(len(df_features)),
        "failed_count": int(len(df_failed)),
        "cache_hits": int(cache_hits),
        "tempo_reliable_count": int(df_features["tempo_reliable"].sum()) if not df_features.empty else 0,
        "mel_cached": bool(extract_mel and len(mel_tensors) > 0),
        "mel_shape": [int(n_mels), int(target_mel_frames)] if extract_mel and mel_tensors else None,
        "features_parquet": str(features_parquet) if features_parquet.is_file() else None,
        "failed_tracks_csv": str(failed_csv),
        "mel_npz": str(mel_npz) if (extract_mel and mel_npz.is_file()) else None,
        "feature_count": len(FEATURE_NAMES),
        "features_sha256": hashlib.sha256(features_parquet.read_bytes()).hexdigest() if features_parquet.is_file() else None,
    }
    status_json.write_text(json.dumps(status_payload, indent=2), encoding="utf-8")
    return status_payload

"""Deterministic batch audio feature extraction, Mel-spectrogram caching, and error auditing."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import pandas as pd
import soundfile as sf

from src.audio.validator import _compute_sha256
from src.config import PROJECT_ROOT
from src.data.atomic_io import (
    atomic_write_csv,
    atomic_write_npz,
    atomic_write_parquet,
    atomic_write_text,
    sha256_file,
)
from src.data.canonical_schema_v2 import assert_no_synthetic_records
from src.feature_extraction.extractor import (
    FEATURE_NAMES,
    extract_features_from_waveform,
    select_deterministic_window,
)

logger = logging.getLogger(__name__)

CACHE_SCHEMA_VERSION = "musicscope_fe_v3_65f_mel64"
EXTRACTOR_NAME = "musicscope_librosa_mel"
EXTRACTOR_CODE_VERSION = "2.1.0"


def _run_pipeline_step(name: str, fn: Any, *args: Any, **kwargs: Any) -> Any:
    """Attach the exact pipeline/Librosa operation to extraction errors."""
    try:
        return fn(*args, **kwargs)
    except Exception as exc:
        raise RuntimeError(f"{name} failed: {exc!r}") from exc


def compute_extractor_fingerprint(
    *,
    target_sr: int = 22050,
    min_duration_s: float = 1.0,
    window_seconds: float = 30.0,
    extract_mel: bool = True,
    n_mels: int = 64,
    target_mel_frames: int = 128,
) -> tuple[str, dict[str, Any]]:
    """Compute deterministic SHA-256 fingerprint over all extractor settings and library versions."""
    spec = {
        "extractor_name": EXTRACTOR_NAME,
        "extractor_version": EXTRACTOR_CODE_VERSION,
        "cache_schema_version": CACHE_SCHEMA_VERSION,
        "target_sample_rate_hz": int(target_sr),
        "min_duration_s": float(min_duration_s),
        "window_seconds": float(window_seconds),
        "extract_mel": bool(extract_mel),
        "n_mels": int(n_mels) if extract_mel else 0,
        "target_mel_frames": int(target_mel_frames) if extract_mel else 0,
        "feature_names_sha256": hashlib.sha256("|".join(FEATURE_NAMES).encode("utf-8")).hexdigest(),
        "library_versions": {
            "librosa": librosa.__version__,
            "numpy": np.__version__,
            "soundfile": sf.__version__,
        },
    }
    digest = hashlib.sha256(json.dumps(spec, sort_keys=True).encode("utf-8")).hexdigest()
    return digest, spec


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
    onset_env = _run_pipeline_step("tempo_reliability.onset_strength", librosa.onset.onset_strength, y=win, sr=sr, hop_length=hop_length)
    if float(np.max(onset_env)) <= 1e-6:
        return False, 0.0
    tempo_arr, beat_frames = _run_pipeline_step("tempo_reliability.beat_track", librosa.beat.beat_track, onset_envelope=onset_env, sr=sr, hop_length=hop_length)
    tempo_val = float(np.asarray(tempo_arr).reshape(-1)[0])
    if not (30.0 <= tempo_val <= 240.0) or len(beat_frames) < 4:
        return False, 0.0
    ibi = np.diff(_run_pipeline_step("tempo_reliability.frames_to_time", librosa.frames_to_time, beat_frames, sr=sr, hop_length=hop_length))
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
    mel = _run_pipeline_step(
        "log_mel.melspectrogram",
        librosa.feature.melspectrogram,
        y=win,
        sr=sr,
        n_mels=n_mels,
        n_fft=n_fft,
        hop_length=hop_length,
        power=2.0,
    )
    log_mel = _run_pipeline_step("log_mel.power_to_db", librosa.power_to_db, mel, ref=np.max).astype(np.float32)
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
        if mel_tensor is not None:
            if mel_tensor.shape != (n_mels, target_mel_frames) or not bool(np.all(np.isfinite(mel_tensor))):
                raise ValueError(f"Invalid Mel spectrogram tensor shape/finiteness: {mel_tensor.shape}")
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
    acoustic_only: bool = False,
    source_root: Path | None = None,
    cache_subdir: str | None = None,
) -> dict[str, Any]:
    """Extract 65 Librosa features + optional log-Mel spectrograms with cryptographic (audio_sha256, extractor_fingerprint) caching & atomic writes."""
    assert_no_synthetic_records(catalog_df, dataset_id=dataset_id, context="extract_and_cache_dataset_features")
    cache_dir = get_dataset_cache_dir(cache_subdir if cache_subdir else dataset_id, cache_root=cache_root)
    cache_dir.mkdir(parents=True, exist_ok=True)
    features_parquet = cache_dir / "features.parquet"
    failed_csv = cache_dir / "failed_tracks.csv"
    mel_npz = cache_dir / "mel_spectrograms.npz"
    status_json = cache_dir / "extraction_status.json"

    extractor_fingerprint, fingerprint_spec = compute_extractor_fingerprint(
        target_sr=target_sr,
        min_duration_s=min_duration_s,
        window_seconds=window_seconds,
        extract_mel=extract_mel,
        n_mels=n_mels,
        target_mel_frames=target_mel_frames,
    )

    work = catalog_df.copy()
    if "audio_path" not in work.columns:
        raise ValueError("catalog_df must include 'audio_path' column")
    work = work[work["audio_path"].notna() & (work["audio_path"].astype(str) != "")].copy()
    if max_tracks is not None:
        work = work.head(max_tracks).copy()

    # Load existing cache entries ONLY if both (audio_sha256, extractor_fingerprint) match
    existing_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    existing_mel_by_tid: dict[str, np.ndarray] = {}
    if not force_recompute and features_parquet.is_file():
        try:
            prev_df = pd.read_parquet(features_parquet)
            req_cache_cols = {"audio_sha256", "extractor_fingerprint", "cache_schema_version", "track_id", *FEATURE_NAMES}
            if req_cache_cols.issubset(prev_df.columns):
                valid_prev = prev_df[
                    (prev_df["cache_schema_version"] == CACHE_SCHEMA_VERSION)
                    & (prev_df["extractor_fingerprint"] == extractor_fingerprint)
                ]
                for rec in valid_prev.to_dict(orient="records"):
                    key = (str(rec["audio_sha256"]), str(rec["extractor_fingerprint"]))
                    existing_by_key[key] = rec
            if extract_mel and mel_npz.is_file():
                with np.load(mel_npz) as npz:
                    for k in npz.files:
                        arr = npz[k]
                        if arr.shape == (n_mels, target_mel_frames) and bool(np.all(np.isfinite(arr))):
                            existing_mel_by_tid[str(k)] = arr
        except Exception as exc:
            logger.warning("Ignoring stale/unreadable feature cache for %s: %r", dataset_id, exc)

    rows: list[dict[str, Any]] = []
    failed_rows: list[dict[str, Any]] = []
    mel_tensors: dict[str, np.ndarray] = {}
    pending_tasks: list[tuple[dict[str, Any], str, int, float, float, bool, int, int]] = []
    cache_hits = 0

    for rec in work.to_dict(orient="records"):
        tid = str(rec["track_id"])
        raw_p = Path(str(rec["audio_path"]))
        resolved_p = raw_p if raw_p.is_absolute() or source_root is None else (Path(source_root) / raw_p)
        rec_exec = dict(rec)
        rec_exec["audio_path"] = str(resolved_p)

        actual_sha: str | None = None
        if resolved_p.is_file() and existing_by_key:
            actual_sha = _compute_sha256(resolved_p)
            # Also verify upstream declared SHA if supplied on Schema v2 input
            decl_sha = rec.get("audio_sha256")
            if isinstance(decl_sha, str) and decl_sha.strip() and decl_sha.strip().lower() != actual_sha:
                failed_rows.append(
                    {
                        "track_id": tid,
                        "dataset_id": dataset_id,
                        "audio_path": str(resolved_p),
                        "status": "FAIL_CHECKSUM",
                        "error": f"Audio SHA-256 mismatch against declared canonical hash ({actual_sha} != {decl_sha})",
                    }
                )
                continue

        cached_rec = existing_by_key.get((actual_sha or "", extractor_fingerprint)) if actual_sha else None
        mel_ok = (not extract_mel) or (
            cached_rec is not None and str(cached_rec.get("track_id", "")) in existing_mel_by_tid
        )
        if cached_rec is not None and mel_ok:
            hit_row = dict(cached_rec)
            hit_row["track_id"] = tid
            hit_row["audio_path"] = str(raw_p if acoustic_only else resolved_p)
            rows.append(hit_row)
            if extract_mel:
                prev_tid = str(cached_rec["track_id"])
                mel_tensors[tid] = existing_mel_by_tid[prev_tid]
            cache_hits += 1
            continue

        pending_tasks.append(
            (rec_exec, dataset_id, target_sr, min_duration_s, window_seconds, extract_mel, n_mels, target_mel_frames)
        )

    if pending_tasks:
        main_mod = sys.modules.get("__main__")
        main_file = str(getattr(main_mod, "__file__", "") or "")
        can_spawn = bool(main_file and main_file not in {"<stdin>", "<string>"} and Path(main_file).is_file())
        if n_workers > 1 and len(pending_tasks) >= 4 and can_spawn:
            with ProcessPoolExecutor(max_workers=n_workers) as pool:
                results_iter = pool.map(_extract_single_track_payload, pending_tasks, chunksize=8)
                results = list(results_iter)
        else:
            if n_workers > 1 and not can_spawn:
                logger.info("ProcessPoolExecutor skipped on non-file Windows __main__ (%r); running deterministically in-process.", main_file)
            results = [_extract_single_track_payload(t) for t in pending_tasks]

        for ok_item, payload, mel_arr in results:
            if ok_item:
                payload["extractor_fingerprint"] = extractor_fingerprint
                rows.append(payload)
                if extract_mel and mel_arr is not None:
                    mel_tensors[str(payload["track_id"])] = mel_arr
            else:
                failed_rows.append(payload)

    df_features = pd.DataFrame(rows)
    if not df_features.empty and acoustic_only:
        acoustic_cols = [
            "track_id",
            "dataset_id",
            "audio_path",
            "audio_sha256",
            "audio_size_bytes",
            "native_sample_rate_hz",
            "target_sample_rate_hz",
            "duration_seconds",
            "tempo_reliable",
            "tempo_stability_score",
            "cache_schema_version",
            "extractor_fingerprint",
            *FEATURE_NAMES,
        ]
        df_features = df_features[acoustic_cols].copy()

    # Numerical finiteness & alignment guard BEFORE any atomic write
    if not df_features.empty:
        feat_vals = df_features[list(FEATURE_NAMES)].to_numpy(dtype=np.float64)
        if not bool(np.all(np.isfinite(feat_vals))):
            raise ValueError("Extracted acoustic feature table contains non-finite values.")
        if extract_mel and set(df_features["track_id"].astype(str)) != set(mel_tensors.keys()):
            raise AssertionError("Mel spectrogram keys do not align 1-to-1 with extracted tabular rows.")

    df_failed = pd.DataFrame(
        failed_rows,
        columns=["track_id", "dataset_id", "audio_path", "status", "error"],
    )

    if not df_features.empty:
        atomic_write_parquet(df_features, features_parquet)
    elif features_parquet.is_file() and force_recompute:
        features_parquet.unlink()

    atomic_write_csv(df_failed, failed_csv)

    if extract_mel and mel_tensors:
        atomic_write_npz(mel_tensors, mel_npz)

    status_payload = {
        "dataset_id": dataset_id,
        "status": "VERIFIED" if len(df_features) > 0 else ("FAILED_ALL" if len(df_failed) > 0 else "NO_AUDIO_INPUT"),
        "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
        "cache_schema_version": CACHE_SCHEMA_VERSION,
        "extractor_fingerprint": extractor_fingerprint,
        "extractor_spec": fingerprint_spec,
        "decoupled_acoustic_only": bool(acoustic_only),
        "target_sample_rate_hz": int(target_sr),
        "input_candidates": int(len(work)),
        "extracted_count": int(len(df_features)),
        "failed_count": int(len(df_failed)),
        "cache_hits": int(cache_hits),
        "unique_sha256_count": int(df_features["audio_sha256"].nunique()) if not df_features.empty else 0,
        "tempo_reliable_count": int(df_features["tempo_reliable"].sum()) if not df_features.empty else 0,
        "mel_cached": bool(extract_mel and len(mel_tensors) > 0),
        "mel_shape": [int(n_mels), int(target_mel_frames)] if extract_mel and mel_tensors else None,
        "features_parquet": str(features_parquet) if features_parquet.is_file() else None,
        "failed_tracks_csv": str(failed_csv),
        "mel_npz": str(mel_npz) if (extract_mel and mel_npz.is_file()) else None,
        "feature_count": len(FEATURE_NAMES),
        "features_sha256": sha256_file(features_parquet) if features_parquet.is_file() else None,
        "mel_npz_sha256": sha256_file(mel_npz) if (extract_mel and mel_npz.is_file()) else None,
    }
    atomic_write_text(status_json, json.dumps(status_payload, indent=2))
    return status_payload


def extract_v2_acoustic_cache(
    dataset_id: str = "gtzan",
    *,
    eligible_parquet: Path | None = None,
    source_root: Path | None = None,
    cache_root: Path | None = None,
    force_recompute: bool = False,
    n_workers: int = 4,
) -> dict[str, Any]:
    """Build decoupled v2 acoustic cache keyed by (audio_sha256, extractor_fingerprint) from verified Schema v2 eligible rows."""
    mig_pq = Path(eligible_parquet) if eligible_parquet is not None else (
        PROJECT_ROOT / "data" / "processed" / "migration" / dataset_id / "eligible_tracks.parquet"
    )
    src_dir = Path(source_root) if source_root is not None else (PROJECT_ROOT / "data" / "backup" / dataset_id)
    v2_root = Path(cache_root) if cache_root is not None else (PROJECT_ROOT / "data" / "processed" / "cache_v2")

    df_elig = pd.read_parquet(mig_pq)
    assert_no_synthetic_records(df_elig, dataset_id=dataset_id, context="extract_v2_acoustic_cache")
    if not bool(df_elig["is_eligible"].all()):
        raise AssertionError("Refusing to populate acoustic feature cache from ineligible canonical rows.")

    # Verify every track's raw audio bytes match canonical migration SHA-256 BEFORE extracting features
    for row in df_elig[["track_id", "audio_path", "audio_sha256"]].itertuples(index=False):
        ap = src_dir / str(row.audio_path)
        if not ap.is_file() or _compute_sha256(ap) != str(row.audio_sha256):
            raise AssertionError(f"Audio byte integrity failure before cache generation on {row.track_id}")

    status = extract_and_cache_dataset_features(
        dataset_id=dataset_id,
        catalog_df=df_elig,
        cache_root=v2_root,
        target_sr=22050,
        min_duration_s=1.0,
        window_seconds=30.0,
        extract_mel=True,
        n_mels=64,
        target_mel_frames=128,
        force_recompute=force_recompute,
        n_workers=n_workers,
        acoustic_only=True,
        source_root=src_dir,
        cache_subdir=f"{dataset_id}/acoustic",
    )
    return status


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Extract decoupled v2 acoustic feature cache.")
    parser.add_argument("--dataset", default="gtzan")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    res = extract_v2_acoustic_cache(dataset_id=args.dataset, n_workers=args.workers, force_recompute=args.force)
    print(json.dumps(res, indent=2))

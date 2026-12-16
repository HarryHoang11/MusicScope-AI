"""Independent Librosa acoustic feature extractor (no Spotify features)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import pandas as pd

from src.audio.validator import validate_audio_file

SAMPLE_RATE_HZ = 22050
N_FFT = 2048
HOP_LENGTH = 512
MAX_ANALYSIS_SECONDS = 30.0
MIN_DURATION_SECONDS = 1.0


@dataclass(frozen=True)
class FeatureDefinition:
    """Metadata specification for a single signal feature."""

    name: str
    group: str
    meaning: str
    unit: str
    method: str


def _build_feature_definitions() -> list[FeatureDefinition]:
    defs: list[FeatureDefinition] = [
        FeatureDefinition("tempo_bpm", "Rhythm", "Estimated beat tempo", "BPM", "librosa.feature.tempo"),
        FeatureDefinition("onset_strength_mean", "Rhythm", "Mean spectral flux onset strength", "relative", "librosa.onset.onset_strength mean"),
        FeatureDefinition("onset_strength_std", "Rhythm", "Std of spectral flux onset strength", "relative", "librosa.onset.onset_strength std"),
        FeatureDefinition("rms_mean", "Time-domain", "Mean root-mean-square energy", "amplitude", "librosa.feature.rms mean"),
        FeatureDefinition("rms_std", "Time-domain", "Std of root-mean-square energy", "amplitude", "librosa.feature.rms std"),
        FeatureDefinition("zcr_mean", "Time-domain", "Mean zero-crossing rate", "ratio/frame", "librosa.feature.zero_crossing_rate mean"),
        FeatureDefinition("zcr_std", "Time-domain", "Std of zero-crossing rate", "ratio/frame", "librosa.feature.zero_crossing_rate std"),
        FeatureDefinition("spectral_centroid_mean", "Spectral", "Mean spectral center of mass", "Hz", "librosa.feature.spectral_centroid mean"),
        FeatureDefinition("spectral_centroid_std", "Spectral", "Std of spectral centroid", "Hz", "librosa.feature.spectral_centroid std"),
        FeatureDefinition("spectral_bandwidth_mean", "Spectral", "Mean spectral spread around centroid", "Hz", "librosa.feature.spectral_bandwidth mean"),
        FeatureDefinition("spectral_bandwidth_std", "Spectral", "Std of spectral bandwidth", "Hz", "librosa.feature.spectral_bandwidth std"),
        FeatureDefinition("spectral_rolloff_mean", "Spectral", "Mean 85% energy rolloff frequency", "Hz", "librosa.feature.spectral_rolloff mean"),
        FeatureDefinition("spectral_rolloff_std", "Spectral", "Std of spectral rolloff frequency", "Hz", "librosa.feature.spectral_rolloff std"),
        FeatureDefinition("spectral_contrast_mean", "Spectral", "Mean peak-to-valley spectral contrast", "dB", "librosa.feature.spectral_contrast mean"),
        FeatureDefinition("spectral_contrast_std", "Spectral", "Std of spectral contrast across bands", "dB", "librosa.feature.spectral_contrast std"),
    ]
    for i in range(1, 14):
        defs.append(FeatureDefinition(f"mfcc_{i:02d}_mean", "Cepstral", f"Mean MFCC coefficient {i}", "log-energy", "librosa.feature.mfcc mean"))
        defs.append(FeatureDefinition(f"mfcc_{i:02d}_std", "Cepstral", f"Std of MFCC coefficient {i}", "log-energy", "librosa.feature.mfcc std"))
    for i in range(1, 13):
        defs.append(FeatureDefinition(f"chroma_{i:02d}_mean", "Harmonic", f"Mean chroma pitch-class bin {i}", "normalized energy", "librosa.feature.chroma_stft mean"))
        defs.append(FeatureDefinition(f"chroma_{i:02d}_std", "Harmonic", f"Std of chroma pitch-class bin {i}", "normalized energy", "librosa.feature.chroma_stft std"))
    return defs


FEATURE_DEFINITIONS: tuple[FeatureDefinition, ...] = tuple(_build_feature_definitions())
FEATURE_NAMES: tuple[str, ...] = tuple(d.name for d in FEATURE_DEFINITIONS)


def get_feature_catalog_df() -> pd.DataFrame:
    """Return DataFrame documenting every extracted feature with units, methods, and runtime params."""
    rows = []
    for d in FEATURE_DEFINITIONS:
        item = asdict(d)
        item["sample_rate_hz"] = SAMPLE_RATE_HZ
        item["frame_length"] = N_FFT
        item["hop_length"] = HOP_LENGTH
        item["software_version"] = f"librosa=={librosa.__version__}"
        rows.append(item)
    return pd.DataFrame(rows)


def select_deterministic_window(y: np.ndarray, sr: int, max_seconds: float = MAX_ANALYSIS_SECONDS) -> np.ndarray:
    """Extract centered fixed-duration segment or full signal if shorter."""
    max_samples = int(round(max_seconds * sr))
    if y.size <= max_samples:
        return y
    start = (y.size - max_samples) // 2
    return y[start : start + max_samples]


def _run_feature_step(name: str, fn: Any, **kwargs: Any) -> Any:
    """Add the failing Librosa operation to extraction errors for cross-version diagnosis."""
    try:
        return fn(**kwargs)
    except Exception as exc:
        raise RuntimeError(f"{name} failed: {exc!r}") from exc


def extract_features_from_waveform(
    y: np.ndarray,
    sr: int = SAMPLE_RATE_HZ,
    n_fft: int = N_FFT,
    hop_length: int = HOP_LENGTH,
) -> dict[str, float]:
    """Compute all 65 documented Librosa acoustic descriptors from a validated mono waveform."""
    if y.ndim != 1 or y.size == 0:
        raise ValueError("Waveform must be a non-empty 1-D mono array")
    if not np.all(np.isfinite(y)):
        raise ValueError("Waveform contains NaN or Inf values")
    if float(y.size) / float(sr) < MIN_DURATION_SECONDS:
        raise ValueError("Audio duration is shorter than minimum threshold")

    y_win = select_deterministic_window(y.astype(np.float32, copy=False), sr)

    tempo_arr = _run_feature_step("librosa.feature.tempo", librosa.feature.tempo, y=y_win, sr=sr, hop_length=hop_length)
    tempo_val = float(np.atleast_1d(tempo_arr)[0])

    onset_env = _run_feature_step("librosa.onset.onset_strength", librosa.onset.onset_strength, y=y_win, sr=sr, hop_length=hop_length)
    rms = _run_feature_step("librosa.feature.rms", librosa.feature.rms, y=y_win, frame_length=n_fft, hop_length=hop_length)[0]
    zcr = _run_feature_step("librosa.feature.zero_crossing_rate", librosa.feature.zero_crossing_rate, y=y_win, frame_length=n_fft, hop_length=hop_length)[0]
    centroid = _run_feature_step("librosa.feature.spectral_centroid", librosa.feature.spectral_centroid, y=y_win, sr=sr, n_fft=n_fft, hop_length=hop_length)[0]
    bandwidth = _run_feature_step("librosa.feature.spectral_bandwidth", librosa.feature.spectral_bandwidth, y=y_win, sr=sr, n_fft=n_fft, hop_length=hop_length)[0]
    rolloff = _run_feature_step("librosa.feature.spectral_rolloff", librosa.feature.spectral_rolloff, y=y_win, sr=sr, n_fft=n_fft, hop_length=hop_length)[0]
    contrast = _run_feature_step("librosa.feature.spectral_contrast", librosa.feature.spectral_contrast, y=y_win, sr=sr, n_fft=n_fft, hop_length=hop_length)
    mfcc = _run_feature_step("librosa.feature.mfcc", librosa.feature.mfcc, y=y_win, sr=sr, n_mfcc=13, n_fft=n_fft, hop_length=hop_length)
    chroma = _run_feature_step("librosa.feature.chroma_stft", librosa.feature.chroma_stft, y=y_win, sr=sr, n_fft=n_fft, hop_length=hop_length)

    feats: dict[str, float] = {
        "tempo_bpm": tempo_val,
        "onset_strength_mean": float(np.mean(onset_env)),
        "onset_strength_std": float(np.std(onset_env)),
        "rms_mean": float(np.mean(rms)),
        "rms_std": float(np.std(rms)),
        "zcr_mean": float(np.mean(zcr)),
        "zcr_std": float(np.std(zcr)),
        "spectral_centroid_mean": float(np.mean(centroid)),
        "spectral_centroid_std": float(np.std(centroid)),
        "spectral_bandwidth_mean": float(np.mean(bandwidth)),
        "spectral_bandwidth_std": float(np.std(bandwidth)),
        "spectral_rolloff_mean": float(np.mean(rolloff)),
        "spectral_rolloff_std": float(np.std(rolloff)),
        "spectral_contrast_mean": float(np.mean(contrast)),
        "spectral_contrast_std": float(np.std(contrast)),
    }
    for idx in range(13):
        feats[f"mfcc_{idx + 1:02d}_mean"] = float(np.mean(mfcc[idx]))
        feats[f"mfcc_{idx + 1:02d}_std"] = float(np.std(mfcc[idx]))
    for idx in range(12):
        feats[f"chroma_{idx + 1:02d}_mean"] = float(np.mean(chroma[idx]))
        feats[f"chroma_{idx + 1:02d}_std"] = float(np.std(chroma[idx]))

    if not all(np.isfinite(v) for v in feats.values()):
        raise ValueError("Extracted features contain NaN or Inf")
    return feats


def extract_features_from_file(
    audio_path: Path,
    expected_sha256: str | None = None,
    expected_duration_s: float | None = None,
    min_duration_s: float = MIN_DURATION_SECONDS,
) -> dict[str, Any]:
    """Validate audio integrity first, then extract Librosa features and signal summaries."""
    val = validate_audio_file(
        audio_path,
        expected_sha256=expected_sha256,
        expected_duration=expected_duration_s,
        target_sr=SAMPLE_RATE_HZ,
        min_duration_s=min_duration_s,
    )
    if val.status != "PASS":
        raise ValueError(f"Audio failed integrity validation ({val.status}): {val.error}")

    y, sr = librosa.load(str(audio_path), sr=SAMPLE_RATE_HZ, mono=True)
    feats = extract_features_from_waveform(y, sr=sr)
    return {
        "validation": val,
        "waveform": y,
        "sample_rate_hz": sr,
        "features": feats,
        "feature_config_id": "librosa_v1_65f",
        "extractor_version": f"librosa=={librosa.__version__}",
    }


def extract_pilot_feature_table(
    pilot_actual_csv: Path,
    output_parquet: Path,
) -> pd.DataFrame:
    """Extract Branch A feature table ONLY from verified locally available audio files."""
    if not pilot_actual_csv.is_file():
        raise RuntimeError(
            "REAL AUDIO PILOT BLOCKED: verified pilot manifest is missing. "
            f"Expected manifest: {pilot_actual_csv}. Refusing to run dataset feature extraction."
        )

    pilot_df = pd.read_csv(pilot_actual_csv)
    if pilot_df.empty:
        raise RuntimeError(
            "REAL AUDIO PILOT BLOCKED: pilot_actual.csv contains 0 verified audio tracks. "
            "Refusing to run dataset feature extraction without verified real audio."
        )

    rows: list[dict[str, Any]] = []
    for rec in pilot_df.to_dict(orient="records"):
        res = extract_features_from_file(
            Path(rec["local_audio_path"]),
            expected_sha256=rec["expected_sha256"],
            expected_duration_s=float(rec["duration_metadata_s"]),
        )
        val = res["validation"]
        row = {
            "track_id": rec["track_id"],
            "artist_id": rec["artist_id"],
            "audio_checksum_sha256": val.sha256,
            "duration_seconds": val.duration_seconds,
            "sample_rate_hz": res["sample_rate_hz"],
            "feature_config_id": res["feature_config_id"],
            "extractor_version": res["extractor_version"],
            "extraction_status": "OK",
        }
        row.update(res["features"])
        rows.append(row)

    out_df = pd.DataFrame(rows)
    output_parquet.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_parquet(output_parquet, index=False)
    return out_df

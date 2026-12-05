"""Unit tests for Librosa feature catalog, ephemeral audio DSP, and safety blockers."""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from src.feature_extraction.extractor import (
    FEATURE_NAMES,
    extract_features_from_file,
    extract_features_from_waveform,
    extract_pilot_feature_table,
    get_feature_catalog_df,
)
from src.services.analytics_service import analyze_uploaded_audio_bytes


def test_feature_catalog_complete_65_descriptors() -> None:
    assert len(FEATURE_NAMES) == 65
    cat_df = get_feature_catalog_df()
    assert len(cat_df) == 65
    assert set(cat_df["name"]) == set(FEATURE_NAMES)
    assert (cat_df["unit"].astype(str).str.len() > 0).all()
    assert (cat_df["method"].astype(str).str.len() > 0).all()


def test_extract_features_from_synthetic_harmonic_waveform() -> None:
    sr = 22050
    t = np.linspace(0.0, 4.0, sr * 4, endpoint=False)
    y = (0.4 * np.sin(2 * np.pi * 220.0 * t) + 0.2 * np.sin(2 * np.pi * 440.0 * t)).astype(np.float32)

    feats = extract_features_from_waveform(y, sr=sr)
    assert len(feats) == 65
    assert set(feats.keys()) == set(FEATURE_NAMES)
    assert all(np.isfinite(val) for val in feats.values())
    assert feats["rms_mean"] > 0.1
    assert 150.0 < feats["spectral_centroid_mean"] < 2000.0


def test_extract_features_rejects_invalid_waveforms() -> None:
    with pytest.raises(ValueError, match="empty"):
        extract_features_from_waveform(np.array([], dtype=np.float32), sr=22050)
    with pytest.raises(ValueError, match="shorter"):
        extract_features_from_waveform(np.zeros(2205, dtype=np.float32), sr=22050)
    bad = np.ones(22050 * 2, dtype=np.float32)
    bad[10] = np.nan
    with pytest.raises(ValueError, match="NaN"):
        extract_features_from_waveform(bad, sr=22050)


def test_ephemeral_uploaded_audio_bytes_and_cleanup(tmp_path: Path) -> None:
    sr = 22050
    t = np.linspace(0.0, 2.5, int(sr * 2.5), endpoint=False)
    sig = (0.3 * np.sin(2 * np.pi * 440.0 * t)).astype(np.float32)

    wav_path = tmp_path / "tone.wav"
    sf.write(wav_path, sig, sr, format="WAV")
    file_out = extract_features_from_file(wav_path)
    assert file_out["validation"].status == "PASS"
    assert len(file_out["features"]) == 65

    buf = io.BytesIO()
    sf.write(buf, sig, sr, format="WAV")
    upload_out = analyze_uploaded_audio_bytes(buf.getvalue(), "tone.wav")
    assert upload_out["filename"] == "tone.wav"
    assert upload_out["classification_available"] is False
    assert len(upload_out["features"]) == 65

    with pytest.raises(ValueError, match="Unsupported audio format"):
        analyze_uploaded_audio_bytes(b"hello", "bad.txt")
    with pytest.raises(ValueError, match="empty"):
        analyze_uploaded_audio_bytes(b"", "empty.wav")


def test_extract_pilot_feature_table_blocks_when_pilot_actual_empty(tmp_path: Path) -> None:
    # Exercise the zero-verified-track safety gate without requiring ignored local manifests.
    empty_manifest = tmp_path / "pilot_actual.csv"
    empty_manifest.write_text(
        "track_id,artist_id,local_audio_path,expected_sha256\n", encoding="utf-8"
    )
    with pytest.raises(RuntimeError, match="REAL AUDIO PILOT BLOCKED"):
        extract_pilot_feature_table(
            empty_manifest,
            tmp_path / "should_not_exist.parquet",
        )



def test_uploaded_audio_filename_is_sanitized_and_controls_are_rejected() -> None:
    sr = 22050
    buffer = io.BytesIO()
    sf.write(buffer, np.zeros(sr * 2, dtype=np.float32), sr, format="WAV")
    result = analyze_uploaded_audio_bytes(buffer.getvalue(), r"..\\folder\\safe.wav")
    assert result["filename"] == "safe.wav"

    with pytest.raises(ValueError, match="Invalid audio filename"):
        analyze_uploaded_audio_bytes(b"not-empty", "../folder/" + "x" * 300 + ".wav")
    with pytest.raises(ValueError, match="Invalid audio filename"):
        analyze_uploaded_audio_bytes(b"not-empty", "bad\x00name.wav")


def test_ephemeral_audio_export_is_in_memory_and_omits_original_filename(tmp_path: Path, monkeypatch) -> None:
    import pandas as pd
    import src.services.analytics_service as service

    monkeypatch.setattr(service, "EXPORTS_DIR", tmp_path / "exports")
    export_df = pd.DataFrame([{"source": "USER_UPLOAD", "tempo_bpm": 120.0}])
    csv_bytes, provenance = service.build_ephemeral_audio_export(
        export_df, data_status="USER_UPLOAD_EPHEMERAL"
    )

    assert b"tempo_bpm" in csv_bytes
    assert b"USER_UPLOAD" in csv_bytes
    assert provenance["source_dataset"] == "USER_UPLOADED_AUDIO_EPHEMERAL"
    assert "filename" not in csv_bytes.decode("utf-8").splitlines()[0]
    assert not (tmp_path / "exports").exists()
    assert provenance["spotify_data_used"] is False


def test_temp_cleanup_failure_does_not_mask_audio_decode_error(tmp_path: Path, monkeypatch, caplog) -> None:
    import logging
    import src.services.analytics_service as service

    class FakeTempFile:
        name = str(tmp_path / "private-upload.wav")

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def write(self, _data: bytes) -> int:
            return len(_data)

    def fail_decode(_path: Path):
        raise ValueError("private decoder detail and path: C:/private/upload.wav")

    def fail_cleanup(_path: Path, *, missing_ok: bool = False) -> None:
        raise OSError("private cleanup path detail")

    monkeypatch.setattr(service.tempfile, "NamedTemporaryFile", lambda **_kwargs: FakeTempFile())
    monkeypatch.setattr(service, "extract_features_from_file", fail_decode)
    monkeypatch.setattr(Path, "unlink", fail_cleanup)

    with caplog.at_level(logging.ERROR, logger="musicscope.safe"):
        with pytest.raises(ValueError, match="private decoder detail"):
            service.analyze_uploaded_audio_bytes(b"audio-bytes", "upload.wav")

    assert "event=audio_temp_cleanup_failed" in caplog.text
    assert "private cleanup path detail" not in caplog.text
    assert "C:/private/upload.wav" not in caplog.text


def test_partial_temp_file_is_removed_when_upload_write_fails(tmp_path: Path, monkeypatch) -> None:
    import src.services.analytics_service as service

    partial_path = tmp_path / "partial-upload.wav"

    class FailingTempFile:
        name = str(partial_path)

        def __enter__(self):
            partial_path.touch()
            return self

        def __exit__(self, *_args):
            return False

        def write(self, _data: bytes) -> int:
            raise OSError("simulated partial write failure")

    monkeypatch.setattr(service.tempfile, "NamedTemporaryFile", lambda **_kwargs: FailingTempFile())

    with pytest.raises(OSError, match="partial write failure"):
        service.analyze_uploaded_audio_bytes(b"audio-bytes", "upload.wav")

    assert not partial_path.exists()

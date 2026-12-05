"""Unit tests for audio decoding and file integrity validation."""

import hashlib
from pathlib import Path

import numpy as np
import soundfile as sf

from src.audio.validator import summarize_audio_validation, validate_audio_file


def test_audio_validator_synthetic_valid_and_failure_modes(tmp_path: Path) -> None:
    sr = 22050
    t = np.linspace(0, 2.0, 2 * sr, endpoint=False, dtype=np.float32)
    stereo = np.stack([0.2 * np.sin(2 * np.pi * 440.0 * t), 0.2 * np.sin(2 * np.pi * 660.0 * t)], axis=1)
    valid_wav = tmp_path / "valid.wav"
    sf.write(str(valid_wav), stereo, sr)
    valid_sha = hashlib.sha256(valid_wav.read_bytes()).hexdigest()

    ok_res = validate_audio_file(valid_wav, expected_sha256=valid_sha, expected_duration=2.0)
    assert ok_res.status == "PASS"
    assert ok_res.soundfile_ok is True
    assert ok_res.librosa_ok is True
    assert ok_res.sample_rate_native == 22050
    assert ok_res.channels_native == 2
    assert ok_res.has_nan_or_inf is False
    assert ok_res.sha256_match is True

    bad_sha = validate_audio_file(valid_wav, expected_sha256="0" * 64)
    assert bad_sha.status == "FAIL_CHECKSUM"

    trunc_res = validate_audio_file(valid_wav, expected_duration=30.0)
    assert trunc_res.status == "FAIL_TRUNCATED"

    empty_file = tmp_path / "empty.mp3"
    empty_file.write_bytes(b"")
    assert validate_audio_file(empty_file).status == "FAIL_EMPTY"

    corrupt_file = tmp_path / "corrupt.mp3"
    corrupt_file.write_bytes(b"NOT_AN_AUDIO_FILE_CONTENT")
    assert validate_audio_file(corrupt_file).status == "FAIL_SOUNDFILE_DECODE"

    missing_file = tmp_path / "missing.mp3"
    assert validate_audio_file(missing_file).status == "FAIL_MISSING"

    agg = summarize_audio_validation([ok_res, bad_sha, trunc_res])
    assert agg["total_checked"] == 3
    assert agg["status_counts"] == {"PASS": 1, "FAIL_CHECKSUM": 1, "FAIL_TRUNCATED": 1}


def test_soundfile_declares_mp3_and_no_unverified_audio_exists() -> None:
    assert "MP3" in sf.available_formats()
    audio_dir = Path("data/raw/audio")
    mp3_files = list(audio_dir.rglob("*.mp3"))
    assert mp3_files == []



def test_audio_validator_rejects_oversized_file_before_metadata_probe(tmp_path: Path, monkeypatch) -> None:
    oversized = tmp_path / "oversized.wav"
    oversized.write_bytes(b"x" * 1024)
    def unexpected_probe(*args, **kwargs):
        raise AssertionError("metadata probe must not run for oversized files")
    monkeypatch.setattr("src.audio.validator.sf.info", unexpected_probe)
    result = validate_audio_file(oversized, max_file_bytes=100)
    assert result.status == "FAIL_TOO_LARGE"


def test_audio_validator_rejects_excessive_duration_before_waveform_decode(tmp_path: Path, monkeypatch) -> None:
    audio = tmp_path / "long.wav"
    audio.write_bytes(b"synthetic-container")
    class Info:
        samplerate = 22050
        channels = 2
        duration = 601.0
    monkeypatch.setattr("src.audio.validator.sf.info", lambda *_: Info())
    def unexpected_decode(*args, **kwargs):
        raise AssertionError("waveform decode must not run for overlong audio")
    monkeypatch.setattr("src.audio.validator.librosa.load", unexpected_decode)
    result = validate_audio_file(audio)
    assert result.status == "FAIL_DURATION"
    assert result.duration_seconds == 601.0


def test_audio_validator_rejects_excessive_channel_count_before_decode(tmp_path: Path, monkeypatch) -> None:
    audio = tmp_path / "many_channels.wav"
    audio.write_bytes(b"synthetic-container")
    class Info:
        samplerate = 22050
        channels = 9
        duration = 2.0
    monkeypatch.setattr("src.audio.validator.sf.info", lambda *_: Info())
    result = validate_audio_file(audio)
    assert result.status == "FAIL_CHANNELS"

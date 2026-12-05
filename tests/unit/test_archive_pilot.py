"""Unit tests for Phase 2.1 archive verification, safe extraction, matching, and Pilot gate."""

import csv
import hashlib
import io
import tarfile
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from src.ingestion.archive_pilot import (
    ArchiveSecurityError,
    audit_tar_members,
    check_archive_staging_readiness,
    evaluate_pilot_quality_gate,
    inspect_archive_readiness,
    match_pilot_candidates,
    safe_extract_tar,
    validate_pilot_extracted_audio,
    verify_archive_checksum,
    write_pilot_matching_csvs,
)


def _make_wav_bytes(freq: float = 440.0, dur: float = 1.5, sr: int = 22050) -> bytes:
    t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
    y = 0.2 * np.sin(2 * np.pi * freq * t)
    buf = io.BytesIO()
    sf.write(buf, y, sr, format="WAV")
    return buf.getvalue()


def _build_tar(path: Path, entries: list[tuple[str, bytes, int | None, str | None]]) -> str:
    """Create tar archive with entries=(name, data, tar_type_override, linkname)."""
    with tarfile.open(path, "w") as tf:
        for name, data, ttype, linkname in entries:
            ti = tarfile.TarInfo(name=name)
            if ttype is not None:
                ti.type = ttype
                ti.size = 0
                if linkname:
                    ti.linkname = linkname
                tf.addfile(ti)
            else:
                ti.size = len(data)
                tf.addfile(ti, io.BytesIO(data))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_archive_checksum_verification(tmp_path: Path) -> None:
    missing = verify_archive_checksum(tmp_path / "missing.tar", "abc")
    assert missing["status"] == "MISSING"
    assert missing["checksum_match"] is False

    tar_path = tmp_path / "ok.tar"
    sha = _build_tar(tar_path, [("10/110.mp3", b"abc", None, None)])
    ok = verify_archive_checksum(tar_path, sha)
    assert ok["status"] == "MATCH"
    assert ok["checksum_match"] is True

    bad = verify_archive_checksum(tar_path, "0" * 64)
    assert bad["status"] == "MISMATCH"
    assert bad["checksum_match"] is False


def test_archive_path_validation_rejects_traversal_abs_and_symlink(tmp_path: Path) -> None:
    target = tmp_path / "extract"
    target.mkdir()

    trav_tar = tmp_path / "trav.tar"
    sha_trav = _build_tar(trav_tar, [("../escape.mp3", b"x", None, None)])
    audit_trav = audit_tar_members(trav_tar, target)
    assert audit_trav["safe_to_extract"] is False
    assert audit_trav["violations"][0]["reason"] == "path_traversal"
    with pytest.raises(ArchiveSecurityError):
        safe_extract_tar(trav_tar, sha_trav, target)

    abs_tar = tmp_path / "abs.tar"
    _build_tar(abs_tar, [("/etc/passwd", b"x", None, None)])
    audit_abs = audit_tar_members(abs_tar, target)
    assert audit_abs["safe_to_extract"] is False
    assert audit_abs["violations"][0]["reason"] == "absolute_path"

    sym_tar = tmp_path / "sym.tar"
    _build_tar(sym_tar, [("10/link.mp3", b"", tarfile.SYMTYPE, "/etc/passwd")])
    audit_sym = audit_tar_members(sym_tar, target)
    assert audit_sym["safe_to_extract"] is False
    assert audit_sym["violations"][0]["reason"] == "symlink_or_hardlink_disallowed"


def test_safe_extraction_budget_and_no_overwrite(tmp_path: Path) -> None:
    tar_path = tmp_path / "valid.tar"
    sha = _build_tar(tar_path, [("10/110.wav", b"hello", None, None)])
    target = tmp_path / "pilot_dir"

    over_budget = audit_tar_members(tar_path, target, max_uncompressed_bytes=2)
    assert over_budget["exceeds_budget"] is True
    assert over_budget["safe_to_extract"] is False

    res = safe_extract_tar(tar_path, sha, target, max_uncompressed_bytes=1024 * 1024)
    assert res["extracted_file_count"] == 1
    assert (target / "10/110.wav").read_bytes() == b"hello"

    # Re-extracting when file exists must be rejected (no overwrite)
    with pytest.raises(ArchiveSecurityError):
        safe_extract_tar(tar_path, sha, target, max_uncompressed_bytes=1024 * 1024)


def test_matching_missing_audio_integrity_and_cross_split_duplicate_detection(tmp_path: Path) -> None:
    wav_a = _make_wav_bytes(440.0)
    wav_b = _make_wav_bytes(660.0)
    # Deliberately reuse wav_a bytes in test split to test cross-split duplicate detector
    tar_path = tmp_path / "pilot.tar"
    tar_sha = _build_tar(
        tar_path,
        [
            ("10/110.wav", wav_a, None, None),
            ("10/210.wav", wav_b, None, None),
            ("10/310.wav", wav_a, None, None),
        ],
    )
    extract_dir = tmp_path / "audio_pilot"
    safe_extract_tar(tar_path, tar_sha, extract_dir, max_uncompressed_bytes=10 * 1024 * 1024)

    cand_csv = tmp_path / "candidates.csv"
    with cand_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "track_id",
                "artist_id",
                "album_id",
                "split_name",
                "official_split_id",
                "audio_relative_path",
                "duration_metadata_s",
                "genre_tags",
                "license_category",
                "license_url",
                "expected_sha256",
                "audio_available_locally",
            ],
        )
        w.writeheader()
        w.writerow(
            {
                "track_id": "track_0000110",
                "artist_id": "artist_1",
                "album_id": "album_1",
                "split_name": "train",
                "official_split_id": "split-0",
                "audio_relative_path": "10/110.wav",
                "duration_metadata_s": "1.5",
                "genre_tags": "rock",
                "license_category": "CC BY",
                "license_url": "u",
                "expected_sha256": hashlib.sha256(wav_a).hexdigest(),
                "audio_available_locally": "False",
            }
        )
        w.writerow(
            {
                "track_id": "track_0000210",
                "artist_id": "artist_2",
                "album_id": "album_2",
                "split_name": "validation",
                "official_split_id": "split-0",
                "audio_relative_path": "10/210.wav",
                "duration_metadata_s": "1.5",
                "genre_tags": "pop",
                "license_category": "CC BY-SA",
                "license_url": "u",
                "expected_sha256": hashlib.sha256(wav_b).hexdigest(),
                "audio_available_locally": "False",
            }
        )
        w.writerow(
            {
                "track_id": "track_0000310",
                "artist_id": "artist_3",
                "album_id": "album_3",
                "split_name": "test",
                "official_split_id": "split-0",
                "audio_relative_path": "10/310.wav",
                "duration_metadata_s": "1.5",
                "genre_tags": "jazz",
                "license_category": "CC BY-NC",
                "license_url": "u",
                "expected_sha256": hashlib.sha256(wav_a).hexdigest(),
                "audio_available_locally": "False",
            }
        )
        w.writerow(
            {
                "track_id": "track_0000910",
                "artist_id": "artist_4",
                "album_id": "album_4",
                "split_name": "test",
                "official_split_id": "split-0",
                "audio_relative_path": "10/910.wav",
                "duration_metadata_s": "1.5",
                "genre_tags": "ambient",
                "license_category": "CC BY",
                "license_url": "u",
                "expected_sha256": "0" * 64,
                "audio_available_locally": "False",
            }
        )

    actual, missing, match_summary = match_pilot_candidates(cand_csv, extract_dir)
    assert match_summary["matched_count"] == 3
    assert match_summary["missing_count"] == 1
    assert missing[0]["track_id"] == "track_0000910"
    assert missing[0]["missing_reason"] == "MISSING_IN_ARCHIVE"

    actual_csv = tmp_path / "pilot_actual.csv"
    missing_csv = tmp_path / "pilot_missing.csv"
    write_pilot_matching_csvs(actual, missing, actual_csv, missing_csv)
    assert actual_csv.is_file() and missing_csv.is_file()

    _, val_summary = validate_pilot_extracted_audio(actual)
    assert val_summary["pass_count"] == 3
    assert val_summary["fail_count"] == 0
    assert val_summary["duplicate_audit"]["cross_split_duplicate_count"] == 1

    blocked_gate = evaluate_pilot_quality_gate(
        checksum_ok=True,
        path_traversal_clean=True,
        matched_count=3,
        expected_min_matched=3,
        license_approved_all=True,
        artist_leakage_free=True,
        track_leakage_free=True,
        cross_split_audio_dup_count=val_summary["duplicate_audit"]["cross_split_duplicate_count"],
        audio_decode_fail_count=val_summary["fail_count"],
        split_counts=match_summary["matched_split_counts"],
    )
    assert blocked_gate["gate_status"] == "BLOCKED"
    assert "7_no_cross_split_audio_sha256_dup" in blocked_gate["failed_checks"]

    pass_gate = evaluate_pilot_quality_gate(
        checksum_ok=True,
        path_traversal_clean=True,
        matched_count=3,
        expected_min_matched=3,
        license_approved_all=True,
        artist_leakage_free=True,
        track_leakage_free=True,
        cross_split_audio_dup_count=0,
        audio_decode_fail_count=0,
        split_counts={"train": 1, "validation": 1, "test": 1},
    )
    assert pass_gate["gate_status"] == "PASS"


def test_inspect_archive_readiness_states_and_missing_audio_never_passes(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    target = tmp_path / "audio_pilot"
    target.mkdir()

    # 1. MISSING
    res_missing = inspect_archive_readiness(tmp_path / "missing.tar", "0" * 64, target)
    assert res_missing["archive_status"] == "MISSING"

    # 2. INVALID_CHECKSUM (must not unpack)
    bad_tar = tmp_path / "corrupt.tar"
    bad_tar.write_bytes(b"not_a_tar")
    res_bad_sha = inspect_archive_readiness(bad_tar, "0" * 64, target)
    assert res_bad_sha["archive_status"] == "INVALID_CHECKSUM"

    # 3. INVALID_ARCHIVE (checksum matches corrupt bytes -> tarfile fails cleanly)
    corrupt_sha = hashlib.sha256(bad_tar.read_bytes()).hexdigest()
    res_corrupt = inspect_archive_readiness(bad_tar, corrupt_sha, target)
    assert res_corrupt["archive_status"] == "INVALID_ARCHIVE"

    # 4. INVALID_ARCHIVE (unsafe traversal even with valid tar checksum)
    unsafe_tar = tmp_path / "unsafe.tar"
    unsafe_sha = _build_tar(unsafe_tar, [("../bad.wav", b"x", None, None)])
    res_unsafe = inspect_archive_readiness(unsafe_tar, unsafe_sha, target)
    assert res_unsafe["archive_status"] == "INVALID_ARCHIVE"

    # 5. VALID_ARCHIVE & safe re-run after fixing bad tar
    good_tar = tmp_path / "good.tar"
    good_sha = _build_tar(good_tar, [("10/110.wav", _make_wav_bytes(), None, None)])
    with caplog.at_level("INFO"):
        res_valid = inspect_archive_readiness(good_tar, good_sha, target)
    assert res_valid["archive_status"] == "VALID_ARCHIVE"
    assert any("Archive validated cleanly" in rec.message for rec in caplog.records)

    # 6. Missing audio (0 rows) must NEVER be considered PASS validation
    _, empty_val_summary = validate_pilot_extracted_audio([])
    assert empty_val_summary["all_passed"] is False
    assert empty_val_summary["validation_status"] == "BLOCKED_NO_AUDIO"


def test_real_staging_readiness_on_workspace() -> None:
    candidates = Path("data/manifests/pilot_candidates_proposed.csv")
    if not candidates.is_file():
        pytest.skip("Optional verified MTG-Jamendo manifests are not present in this clean checkout")
    report = check_archive_staging_readiness(
        archive_path=Path("data/interim/raw_30s_audio-10.tar"),
        expected_sha256="05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a",
        extract_dir=Path("data/interim/audio_pilot"),
        candidates_csv=Path("data/manifests/pilot_candidates_proposed.csv"),
    )
    assert report["disk_sufficient_for_pilot"] is True
    assert report["candidate_manifest_count"] == 349
    assert report["candidate_track_sha256_format_ok"] is True
    assert report["archive_readiness"]["archive_status"] == "MISSING"


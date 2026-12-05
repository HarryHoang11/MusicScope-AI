"""Fail-closed preflight checks before any production model training.

The module validates supplied metadata, official split assignments, license
decisions, and verified-audio manifest records. It never reads audio, downloads
data, fits estimators, or treats synthetic examples as production evidence.
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Any, Iterable

_SPLITS = frozenset({"train", "validation", "test"})
_SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")
_APPROVED_CATEGORIES = frozenset({"CC BY", "CC BY-SA", "CC BY-NC", "CC BY-NC-SA"})


def _field(record: Any, name: str, default: Any = None) -> Any:
    if isinstance(record, dict):
        return record.get(name, default)
    return getattr(record, name, default)


def audit_training_readiness(
    *,
    metadata_records: Iterable[Any],
    split_assignments: Iterable[Any],
    license_entries: Iterable[Any],
    verified_audio_records: Iterable[Any],
    dataset_fingerprint: str | None,
    official_split_id: str,
    data_use_approved: bool,
    is_synthetic: bool = False,
) -> dict[str, Any]:
    """Return an aggregate-only training gate; training is allowed only on full PASS.

    Expected split rows expose track_id, artist_id, and split (train/validation/test).
    License rows expose track_id, license_category, license_status, and
    eligibility_decision. Audio rows expose track_id, sha256, and verified=True from an upstream trusted audio validator.
    """
    for name, flag in (("data_use_approved", data_use_approved), ("is_synthetic", is_synthetic)):
        if not isinstance(flag, bool):
            raise ValueError(f"{name} must be boolean")
    if not isinstance(official_split_id, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", official_split_id):
        raise ValueError("official_split_id is invalid")
    fingerprint_ok = isinstance(dataset_fingerprint, str) and bool(_SHA256_RE.fullmatch(dataset_fingerprint))

    metadata = list(metadata_records)
    splits = list(split_assignments)
    licenses = list(license_entries)
    audio = list(verified_audio_records)

    checks: list[dict[str, Any]] = []

    def add(code: str, passed: bool, count: int, detail: str) -> None:
        checks.append({
            "check": code,
            "status": "PASS" if passed else "FAIL",
            "count": int(count),
            "detail": detail,
        })

    metadata_ids = [str(_field(row, "track_id", "")).strip() for row in metadata]
    metadata_artists = {
        str(_field(row, "track_id", "")).strip(): str(_field(row, "artist_id", "")).strip()
        for row in metadata
        if str(_field(row, "track_id", "")).strip()
    }
    duplicate_metadata = len(metadata_ids) - len(set(value for value in metadata_ids if value))
    missing_identity = sum(not track_id or not metadata_artists.get(track_id) for track_id in metadata_ids)
    metadata_set = set(value for value in metadata_ids if value)

    add("metadata_present", bool(metadata) and not duplicate_metadata and not missing_identity,
        len(metadata), "Metadata có bản ghi và định danh track/artist duy nhất, đầy đủ.")
    add("dataset_fingerprint", fingerprint_ok, int(fingerprint_ok),
        "Dataset fingerprint là SHA-256 hợp lệ." if fingerprint_ok else "Thiếu hoặc sai dataset SHA-256.")

    split_by_track: dict[str, str] = {}
    artist_splits: dict[str, set[str]] = defaultdict(set)
    duplicate_split_rows = 0
    invalid_split_rows = 0
    unknown_split_tracks = 0
    artist_identity_mismatches = 0
    for row in splits:
        track_id = str(_field(row, "track_id", "")).strip()
        artist_id = str(_field(row, "artist_id", "")).strip()
        split = str(_field(row, "split", "")).strip().lower()
        if not track_id or not artist_id or split not in _SPLITS:
            invalid_split_rows += 1
            continue
        if track_id in split_by_track:
            duplicate_split_rows += 1
        split_by_track[track_id] = split
        if track_id not in metadata_set:
            unknown_split_tracks += 1
            canonical_artist_id = artist_id
        else:
            canonical_artist_id = metadata_artists.get(track_id, "")
            if artist_id != canonical_artist_id:
                artist_identity_mismatches += 1
        if canonical_artist_id:
            artist_splits[canonical_artist_id].add(split)

    artist_leakage = sum(1 for values in artist_splits.values() if len(values) > 1)
    split_counts = {name: sum(1 for value in split_by_track.values() if value == name) for name in _SPLITS}
    missing_split_tracks = len(metadata_set - set(split_by_track))
    add("official_split_complete", bool(splits) and not invalid_split_rows and not duplicate_split_rows
        and not unknown_split_tracks and not missing_split_tracks and not artist_identity_mismatches
        and all(split_counts.values()),
        missing_split_tracks + unknown_split_tracks + duplicate_split_rows + invalid_split_rows
        + artist_identity_mismatches,
        "Mỗi track thuộc đúng một split train/validation/test và không thiếu bản ghi.")
    add("artist_disjoint_split", artist_leakage == 0, artist_leakage,
        "Không có artist xuất hiện ở nhiều split." if not artist_leakage
        else "Phát hiện artist bị giao thoa giữa các split.")

    license_counts: dict[str, int] = defaultdict(int)
    eligible_ids: set[str] = set()
    inconsistent_eligible = 0
    for row in licenses:
        track_id = str(_field(row, "track_id", "")).strip()
        if track_id:
            license_counts[track_id] += 1
        if str(_field(row, "eligibility_decision", "")) == "ELIGIBLE":
            category = str(_field(row, "license_category", ""))
            status = str(_field(row, "license_status", ""))
            if category in _APPROVED_CATEGORIES and status == "APPROVED_NONCOMMERCIAL_RESEARCH":
                eligible_ids.add(track_id)
            else:
                inconsistent_eligible += 1
    duplicate_license_ids = sum(count > 1 for count in license_counts.values())
    missing_eligible = len(metadata_set - eligible_ids)
    extra_license_ids = len(set(license_counts) - metadata_set)
    add("license_eligibility", not duplicate_license_ids and not missing_eligible
        and not extra_license_ids and not inconsistent_eligible,
        duplicate_license_ids + missing_eligible + extra_license_ids + inconsistent_eligible,
        "Mọi track đều có quyết định ELIGIBLE hợp lệ, không trùng hoặc thừa license.")

    verified_audio_ids: set[str] = set()
    invalid_audio_records = 0
    duplicate_audio_ids = 0
    for row in audio:
        track_id = str(_field(row, "track_id", "")).strip()
        digest = str(_field(row, "sha256", "")).strip()
        verified = _field(row, "verified", False) is True
        if not track_id or not verified or not _SHA256_RE.fullmatch(digest):
            invalid_audio_records += 1
            continue
        if track_id in verified_audio_ids:
            duplicate_audio_ids += 1
        verified_audio_ids.add(track_id)
    missing_audio = len(metadata_set - verified_audio_ids)
    extra_audio = len(verified_audio_ids - metadata_set)
    add("verified_real_audio", bool(metadata_set) and not missing_audio and not extra_audio
        and not invalid_audio_records and not duplicate_audio_ids,
        missing_audio + extra_audio + invalid_audio_records + duplicate_audio_ids,
        "Mỗi track có audio manifest với SHA-256 và trạng thái xác minh hợp lệ.")

    add("data_use_approval", data_use_approved, int(data_use_approved),
        "Đã có xác nhận quyền sử dụng dữ liệu." if data_use_approved
        else "Chưa có xác nhận quyền sử dụng dữ liệu.")
    add("non_synthetic_dataset", not is_synthetic, int(is_synthetic),
        "Dataset không được đánh dấu synthetic." if not is_synthetic
        else "Dữ liệu synthetic không đủ điều kiện huấn luyện production.")

    failed = [item for item in checks if item["status"] == "FAIL"]
    return {
        "schema_version": 1,
        "overall": "PASS" if not failed else "BLOCKED",
        "training_allowed": not failed,
        "official_split_id": official_split_id,
        "dataset_fingerprint_sha256": dataset_fingerprint.lower() if fingerprint_ok else None,
        "counts": {
            "metadata_tracks": len(metadata_set),
            "split_train": split_counts["train"],
            "split_validation": split_counts["validation"],
            "split_test": split_counts["test"],
            "artists": len(artist_splits),
            "eligible_license_tracks": len(eligible_ids),
            "verified_audio_tracks": len(verified_audio_ids),
        },
        "checks": checks,
        "blocking_check_count": len(failed),
        "artist_identity_mismatches": artist_identity_mismatches,
        "note": "Preflight only: no audio decoding, feature extraction, or model training was performed.",
    }

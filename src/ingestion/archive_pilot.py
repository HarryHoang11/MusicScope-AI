"""Safe Pilot tar archive checksum verification, content auditing, extraction, and track matching."""

from __future__ import annotations

import csv
import json
import logging
import shutil
import tarfile
from collections import Counter, defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from src.audio.validator import AudioValidationResult, validate_audio_file
from src.ingestion.metadata import compute_file_sha256

logger = logging.getLogger(__name__)


class ArchiveSecurityError(ValueError):
    """Raised when a tar archive violates path traversal, symlink, size, or overwrite rules."""


def verify_archive_checksum(archive_path: Path, expected_sha256: str) -> dict[str, Any]:
    """Verify archive file existence and exact SHA-256 match before inspection or extraction."""
    if not archive_path.is_file():
        return {
            "exists": False,
            "path": str(archive_path),
            "expected_sha256": expected_sha256,
            "actual_sha256": "",
            "checksum_match": False,
            "size_bytes": 0,
            "status": "MISSING",
        }
    actual = compute_file_sha256(archive_path)
    match = actual.lower() == expected_sha256.strip().lower()
    return {
        "exists": True,
        "path": str(archive_path),
        "expected_sha256": expected_sha256,
        "actual_sha256": actual,
        "checksum_match": match,
        "size_bytes": archive_path.stat().st_size,
        "status": "MATCH" if match else "MISMATCH",
    }


def _is_unsafe_member_path(name: str) -> str | None:
    """Return reason string if tar member path escapes target root, else None."""
    normalized = name.replace("\\", "/")
    if not normalized:
        return "empty_member_name"
    if normalized.startswith("/") or (len(normalized) >= 2 and normalized[1] == ":"):
        return "absolute_path"
    posix = PurePosixPath(normalized)
    if ".." in posix.parts:
        return "path_traversal"
    return None


def audit_tar_members(
    archive_path: Path,
    target_dir: Path,
    max_uncompressed_bytes: int = 10 * 1024**3,
    min_free_margin_bytes: int = 2 * 1024**3,
) -> dict[str, Any]:
    """Inspect all tar archive members for safety, total size, and overwrite risks."""
    target_resolved = target_dir.resolve()
    violations: list[dict[str, str]] = []
    overwrite_conflicts: list[str] = []
    regular_files: list[dict[str, Any]] = []
    total_size = 0
    dir_count = 0

    with tarfile.open(archive_path, "r:*") as tf:
        members = tf.getmembers()
        for m in members:
            path_issue = _is_unsafe_member_path(m.name)
            if path_issue:
                violations.append({"member": m.name, "reason": path_issue})
                continue

            if m.issym() or m.islnk():
                violations.append({"member": m.name, "reason": "symlink_or_hardlink_disallowed"})
                continue

            if m.isdev() or m.ischr() or m.isblk() or m.isfifo():
                violations.append({"member": m.name, "reason": "special_device_or_fifo_disallowed"})
                continue

            dest = (target_resolved / m.name).resolve()
            if dest != target_resolved and target_resolved not in dest.parents:
                violations.append({"member": m.name, "reason": "resolved_path_escape"})
                continue

            if m.isdir():
                dir_count += 1
                continue

            if not m.isfile():
                violations.append({"member": m.name, "reason": f"unsupported_type_{m.type!r}"})
                continue

            total_size += m.size
            if dest.exists():
                overwrite_conflicts.append(m.name)
            regular_files.append({"name": m.name, "size": m.size})

    free_bytes = shutil.disk_usage(target_dir if target_dir.exists() else target_dir.parent).free
    exceeds_budget = total_size > max_uncompressed_bytes
    exceeds_disk = (total_size + min_free_margin_bytes) > free_bytes

    safe = (
        len(violations) == 0
        and len(overwrite_conflicts) == 0
        and not exceeds_budget
        and not exceeds_disk
    )
    return {
        "archive_path": str(archive_path),
        "target_dir": str(target_dir),
        "total_member_count": len(regular_files) + dir_count + len(violations),
        "regular_file_count": len(regular_files),
        "dir_count": dir_count,
        "total_uncompressed_bytes": total_size,
        "disk_free_bytes": free_bytes,
        "exceeds_budget": exceeds_budget,
        "exceeds_disk_margin": exceeds_disk,
        "violations": violations,
        "overwrite_conflicts": overwrite_conflicts,
        "safe_to_extract": safe,
        "regular_files": [f["name"] for f in regular_files],
    }


def safe_extract_tar(
    archive_path: Path,
    expected_sha256: str,
    target_dir: Path,
    max_uncompressed_bytes: int = 10 * 1024**3,
    min_free_margin_bytes: int = 2 * 1024**3,
) -> dict[str, Any]:
    """Verify checksum and tar member safety, then extract regular files into target_dir."""
    checksum_report = verify_archive_checksum(archive_path, expected_sha256)
    if not checksum_report["checksum_match"]:
        raise ArchiveSecurityError(
            f"Archive checksum check failed ({checksum_report['status']}): {archive_path}"
        )

    target_dir.mkdir(parents=True, exist_ok=True)
    audit = audit_tar_members(
        archive_path,
        target_dir,
        max_uncompressed_bytes=max_uncompressed_bytes,
        min_free_margin_bytes=min_free_margin_bytes,
    )
    if not audit["safe_to_extract"]:
        raise ArchiveSecurityError(
            f"Archive failed safety audit: violations={audit['violations'][:5]}, "
            f"overwrites={audit['overwrite_conflicts'][:5]}, "
            f"exceeds_budget={audit['exceeds_budget']}, exceeds_disk={audit['exceeds_disk_margin']}"
        )

    target_resolved = target_dir.resolve()
    extracted_files: list[str] = []
    with tarfile.open(archive_path, "r:*") as tf:
        for m in tf.getmembers():
            dest = (target_resolved / m.name).resolve()
            if m.isdir():
                dest.mkdir(parents=True, exist_ok=True)
                continue
            if dest.exists():
                raise ArchiveSecurityError(f"Refusing to overwrite existing file: {dest}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            src_stream = tf.extractfile(m)
            if src_stream is None:
                raise ArchiveSecurityError(f"Cannot read archive member stream: {m.name}")
            with src_stream, dest.open("wb") as out_f:
                shutil.copyfileobj(src_stream, out_f)
            extracted_files.append(m.name)

    return {
        "checksum": checksum_report,
        "audit": {k: v for k, v in audit.items() if k != "regular_files"},
        "extracted_file_count": len(extracted_files),
        "extracted_files": extracted_files,
    }


def _track_id_from_rel_path(rel_path: str) -> str:
    stem = Path(rel_path).stem
    return f"track_{int(stem):07d}" if stem.isdigit() else ""


def match_pilot_candidates(
    candidates_csv: Path,
    extracted_root: Path | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Match candidate tracks against extracted audio files by exact TRACK_ID and relative path."""
    with candidates_csv.open("r", encoding="utf-8") as handle:
        candidates = list(csv.DictReader(handle))

    actual: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []
    split_actual: Counter[str] = Counter()
    split_missing: Counter[str] = Counter()

    for row in candidates:
        rel_path = row["audio_relative_path"].replace("\\", "/")
        derived_id = _track_id_from_rel_path(rel_path)
        id_path_consistent = derived_id == row["track_id"]

        candidate_file = (extracted_root / rel_path) if extracted_root is not None else None
        exists_locally = bool(candidate_file is not None and candidate_file.is_file() and id_path_consistent)

        if exists_locally:
            rec = dict(row)
            rec["audio_available_locally"] = "True"
            rec["local_audio_path"] = str(candidate_file)
            rec["match_status"] = "MATCHED"
            actual.append(rec)
            split_actual[row["split_name"]] += 1
        else:
            rec = dict(row)
            rec["audio_available_locally"] = "False"
            if extracted_root is None or not extracted_root.exists():
                rec["missing_reason"] = "ARCHIVE_NOT_EXTRACTED"
            elif not id_path_consistent:
                rec["missing_reason"] = "TRACK_ID_PATH_MISMATCH"
            else:
                rec["missing_reason"] = "MISSING_IN_ARCHIVE"
            missing.append(rec)
            split_missing[row["split_name"]] += 1

    summary = {
        "total_candidates": len(candidates),
        "matched_count": len(actual),
        "missing_count": len(missing),
        "matched_split_counts": dict(split_actual),
        "missing_split_counts": dict(split_missing),
    }
    return actual, missing, summary


def write_pilot_matching_csvs(
    actual_rows: list[dict[str, Any]],
    missing_rows: list[dict[str, Any]],
    actual_csv: Path,
    missing_csv: Path,
) -> None:
    """Write pilot_actual.csv and pilot_missing.csv with explicit headers even when empty."""
    actual_fields = [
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
        "local_audio_path",
        "match_status",
    ]
    missing_fields = [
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
        "missing_reason",
    ]
    actual_csv.parent.mkdir(parents=True, exist_ok=True)
    missing_csv.parent.mkdir(parents=True, exist_ok=True)

    with actual_csv.open("w", newline="", encoding="utf-8") as f_act:
        w = csv.DictWriter(f_act, fieldnames=actual_fields)
        w.writeheader()
        w.writerows(actual_rows)

    with missing_csv.open("w", newline="", encoding="utf-8") as f_mis:
        w = csv.DictWriter(f_mis, fieldnames=missing_fields)
        w.writeheader()
        w.writerows(missing_rows)


def detect_cross_split_audio_duplicates(
    validated_records: list[tuple[dict[str, Any], AudioValidationResult]],
) -> dict[str, Any]:
    """Detect identical actual audio SHA-256 digests appearing across train/validation/test."""
    by_sha: dict[str, list[dict[str, str]]] = defaultdict(list)
    splits_by_sha: dict[str, set[str]] = defaultdict(set)
    for meta, res in validated_records:
        if not res.sha256:
            continue
        by_sha[res.sha256].append(
            {"track_id": meta["track_id"], "artist_id": meta["artist_id"], "split": meta["split_name"]}
        )
        splits_by_sha[res.sha256].add(meta["split_name"])

    cross = {h: items for h, items in by_sha.items() if len(splits_by_sha[h]) > 1}
    within = {h: items for h, items in by_sha.items() if len(splits_by_sha[h]) == 1 and len(items) > 1}
    return {
        "cross_split_duplicate_count": len(cross),
        "within_split_duplicate_count": len(within),
        "cross_split_duplicates": cross,
    }


def validate_pilot_extracted_audio(
    actual_rows: list[dict[str, Any]],
    target_sr: int = 22050,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Run src/audio/validator.py on every matched track and detect cross-split SHA-256 duplicates."""
    paired: list[tuple[dict[str, Any], AudioValidationResult]] = []
    status_counts: Counter[str] = Counter()
    results_dicts: list[dict[str, Any]] = []

    for row in actual_rows:
        dur = float(row["duration_metadata_s"])
        res = validate_audio_file(
            Path(row["local_audio_path"]),
            expected_sha256=row["expected_sha256"],
            expected_duration=dur,
            duration_tolerance_s=3.0,
            target_sr=target_sr,
        )
        paired.append((row, res))
        status_counts[res.status] += 1
        entry = asdict(res)
        entry["track_id"] = row["track_id"]
        entry["split_name"] = row["split_name"]
        results_dicts.append(entry)

    dup_report = detect_cross_split_audio_duplicates(paired)
    all_passed = len(results_dicts) > 0 and status_counts.get("PASS", 0) == len(results_dicts)
    validation_status = (
        "BLOCKED_NO_AUDIO"
        if len(results_dicts) == 0
        else ("PASS" if all_passed else "FAIL")
    )
    summary = {
        "validated_count": len(results_dicts),
        "status_counts": dict(status_counts),
        "pass_count": status_counts.get("PASS", 0),
        "fail_count": len(results_dicts) - status_counts.get("PASS", 0),
        "all_passed": all_passed,
        "validation_status": validation_status,
        "duplicate_audit": dup_report,
    }
    return results_dicts, summary


def inspect_archive_readiness(
    archive_path: Path,
    expected_sha256: str,
    target_dir: Path,
    max_uncompressed_bytes: int = 10 * 1024**3,
    min_free_margin_bytes: int = 2 * 1024**3,
) -> dict[str, Any]:
    """Classify archive strictly into MISSING, INVALID_CHECKSUM, INVALID_ARCHIVE, or VALID_ARCHIVE."""
    checksum = verify_archive_checksum(archive_path, expected_sha256)
    if checksum["status"] == "MISSING":
        logger.warning("Archive missing at %s", archive_path)
        return {
            "archive_status": "MISSING",
            "checksum": checksum,
            "audit": None,
            "error": "Archive file does not exist",
        }

    if not checksum["checksum_match"]:
        logger.error(
            "Archive checksum mismatch for %s: expected=%s actual=%s",
            archive_path,
            expected_sha256,
            checksum["actual_sha256"],
        )
        return {
            "archive_status": "INVALID_CHECKSUM",
            "checksum": checksum,
            "audit": None,
            "error": "Archive SHA-256 does not match expected official checksum",
        }

    try:
        audit = audit_tar_members(
            archive_path,
            target_dir,
            max_uncompressed_bytes=max_uncompressed_bytes,
            min_free_margin_bytes=min_free_margin_bytes,
        )
    except (tarfile.TarError, EOFError, OSError) as exc:
        logger.error("Corrupt or unreadable tar archive %s: %r", archive_path, exc)
        return {
            "archive_status": "INVALID_ARCHIVE",
            "checksum": checksum,
            "audit": None,
            "error": f"Archive unreadable or corrupt tar: {exc!r}",
        }

    if not audit["safe_to_extract"]:
        logger.error("Unsafe archive detected at %s: %s", archive_path, audit["violations"])
        return {
            "archive_status": "INVALID_ARCHIVE",
            "checksum": checksum,
            "audit": {k: v for k, v in audit.items() if k != "regular_files"},
            "error": "Archive failed safety, overwrite, or disk budget audit",
        }

    logger.info(
        "Archive validated cleanly (%d files, %d bytes): %s",
        audit["regular_file_count"],
        audit["total_uncompressed_bytes"],
        archive_path,
    )
    return {
        "archive_status": "VALID_ARCHIVE",
        "checksum": checksum,
        "audit": {k: v for k, v in audit.items() if k != "regular_files"},
        "error": "",
    }


def check_archive_staging_readiness(
    archive_path: Path,
    expected_sha256: str,
    extract_dir: Path,
    candidates_csv: Path,
    min_required_free_bytes: int = 12 * 1024**3,
) -> dict[str, Any]:
    """Verify disk space, staging directories, SHA-256 config, and candidate manifest readiness."""
    interim_dir = archive_path.parent
    disk = shutil.disk_usage(interim_dir if interim_dir.exists() else Path("."))
    interim_items = sorted(p.name for p in interim_dir.iterdir()) if interim_dir.exists() else []
    archive_check = inspect_archive_readiness(archive_path, expected_sha256, extract_dir)

    with candidates_csv.open("r", encoding="utf-8") as handle:
        cand_rows = list(csv.DictReader(handle))

    split_dist = Counter(r["split_name"] for r in cand_rows)
    sha_valid = all(len(r["expected_sha256"]) == 64 for r in cand_rows)

    return {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "disk_free_bytes": disk.free,
        "disk_free_gib": round(disk.free / (1024**3), 2),
        "disk_sufficient_for_pilot": disk.free >= min_required_free_bytes,
        "interim_dir_exists": interim_dir.is_dir(),
        "interim_entries": interim_items,
        "extract_dir": str(extract_dir),
        "extract_dir_empty_or_absent": (not extract_dir.exists()) or (len(list(extract_dir.iterdir())) == 0),
        "expected_tar_sha256": expected_sha256,
        "candidate_manifest_count": len(cand_rows),
        "candidate_split_distribution": dict(split_dist),
        "candidate_track_sha256_format_ok": sha_valid,
        "archive_readiness": archive_check,
    }


def export_readiness_report(report: dict[str, Any], output_path: Path) -> None:
    """Persist staging readiness audit JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def evaluate_pilot_quality_gate(
    checksum_ok: bool,
    path_traversal_clean: bool,
    matched_count: int,
    expected_min_matched: int,
    license_approved_all: bool,
    artist_leakage_free: bool,
    track_leakage_free: bool,
    cross_split_audio_dup_count: int,
    audio_decode_fail_count: int,
    split_counts: dict[str, int],
) -> dict[str, Any]:
    """Evaluate all 9 mandatory Pilot quality gate rules; return PASS only if all succeed."""
    has_all_splits = all(split_counts.get(s, 0) > 0 for s in ("train", "validation", "test"))
    checks = {
        "1_archive_checksum_match": bool(checksum_ok),
        "2_no_path_traversal": bool(path_traversal_clean),
        "3_track_matching_ok": matched_count >= expected_min_matched and matched_count > 0,
        "4_license_approved_all": bool(license_approved_all) and matched_count > 0,
        "5_no_artist_leakage": bool(artist_leakage_free),
        "6_no_track_leakage": bool(track_leakage_free),
        "7_no_cross_split_audio_sha256_dup": cross_split_audio_dup_count == 0,
        "8_audio_decoding_all_passed": audio_decode_fail_count == 0 and matched_count > 0,
        "9_all_three_splits_represented": has_all_splits,
    }
    passed = all(checks.values())
    return {
        "gate_status": "PASS" if passed else "BLOCKED",
        "checks": checks,
        "failed_checks": [k for k, ok in checks.items() if not ok],
    }

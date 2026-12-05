"""Tests for aggregate metadata and license data-quality audits."""

from types import SimpleNamespace

from src.validation.data_quality import audit_data_quality


def record(track_id="track_0000001", duration=30.0, tags=("genre---rock",)):
    return SimpleNamespace(track_id=track_id, duration=duration, tags=tags)


def license(track_id="track_0000001", category="CC BY", status="APPROVED_NONCOMMERCIAL_RESEARCH", decision="ELIGIBLE"):
    return SimpleNamespace(
        track_id=track_id,
        license_category=category,
        license_status=status,
        eligibility_decision=decision,
    )


def test_complete_consistent_dataset_passes():
    result = audit_data_quality(
        [record()],
        {"malformed_row_count": 0, "duplicate_track_ids": []},
        [license()],
    )
    assert result["overall"] == "PASS"
    assert result["licenses"]["eligible_entries"] == 1
    assert all(check["status"] == "PASS" for check in result["checks"])


def test_parser_warnings_degrade_quality_without_failing():
    result = audit_data_quality(
        [record()],
        {"malformed_row_count": 2, "duplicate_track_ids": []},
        None,
    )
    assert result["overall"] == "WARN"
    assert next(c for c in result["checks"] if c["check"] == "malformed_metadata_rows")["count"] == 2


def test_duplicate_ids_and_invalid_durations_fail():
    result = audit_data_quality(
        [record(duration=float("nan"))],
        {"malformed_row_count": 0, "duplicate_track_ids": ["track_1"]},
        None,
    )
    assert result["overall"] == "FAIL"
    statuses = {c["check"]: c["status"] for c in result["checks"]}
    assert statuses["duplicate_metadata_track_ids"] == "FAIL"
    assert statuses["positive_finite_duration"] == "FAIL"


def test_empty_and_duplicate_tags_are_reported():
    result = audit_data_quality(
        [record(tags=()), record(track_id="track_2", tags=("genre---rock", "genre---rock"))],
        {"malformed_row_count": 0, "duplicate_track_ids": []},
    )
    counts = {c["check"]: c["count"] for c in result["checks"]}
    assert counts["nonempty_tags"] == 1
    assert counts["unique_tags_per_track"] == 1


def test_license_coverage_detects_missing_unmatched_and_duplicate_ids():
    result = audit_data_quality(
        [record(), record(track_id="track_2")],
        {"malformed_row_count": 0, "duplicate_track_ids": []},
        [license(), license(), license(track_id="track_3")],
    )
    coverage = next(c for c in result["checks"] if c["check"] == "metadata_license_coverage")
    assert coverage["status"] == "FAIL"
    assert result["licenses"]["missing_for_metadata"] == 1
    assert result["licenses"]["unmatched_to_metadata"] == 1
    assert result["licenses"]["duplicate_track_ids"] == 1


def test_eligible_decision_requires_approved_category_and_status():
    result = audit_data_quality(
        [record()],
        {"malformed_row_count": 0, "duplicate_track_ids": []},
        [license(category="CC BY-ND", status="REQUIRES_REVIEW")],
    )
    check = next(c for c in result["checks"] if c["check"] == "license_decision_consistency")
    assert check["status"] == "FAIL"

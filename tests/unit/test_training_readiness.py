"""Tests for the fail-closed ML training readiness preflight."""
from types import SimpleNamespace

import pytest

from src.evaluation.training_readiness import audit_training_readiness


def row(track_id, artist_id, split):
    return SimpleNamespace(track_id=track_id, artist_id=artist_id, split=split)


def license_row(track_id, category="CC BY", status="APPROVED_NONCOMMERCIAL_RESEARCH", decision="ELIGIBLE"):
    return SimpleNamespace(
        track_id=track_id,
        license_category=category,
        license_status=status,
        eligibility_decision=decision,
    )


def audio_row(track_id, digest=None, verified=True):
    return SimpleNamespace(track_id=track_id, sha256=digest or "a" * 64, verified=verified)


def valid_inputs():
    metadata = [row("track_1", "artist_1", "train"),
                row("track_2", "artist_2", "validation"),
                row("track_3", "artist_3", "test")]
    splits = [row("track_1", "artist_1", "train"),
              row("track_2", "artist_2", "validation"),
              row("track_3", "artist_3", "test")]
    licenses = [license_row("track_1"), license_row("track_2"), license_row("track_3")]
    audio = [audio_row("track_1"), audio_row("track_2"), audio_row("track_3")]
    return metadata, splits, licenses, audio


def audit(data, **overrides):
    metadata, splits, licenses, audio = data
    args = {
        "metadata_records": metadata,
        "split_assignments": splits,
        "license_entries": licenses,
        "verified_audio_records": audio,
        "dataset_fingerprint": "b" * 64,
        "official_split_id": "split-0",
        "data_use_approved": True,
        "is_synthetic": False,
    }
    args.update(overrides)
    return audit_training_readiness(**args)


def test_complete_verified_artist_disjoint_dataset_passes():
    result = audit(valid_inputs())
    assert result["overall"] == "PASS"
    assert result["training_allowed"] is True
    assert result["counts"]["split_train"] == 1
    assert result["counts"]["split_validation"] == 1
    assert result["counts"]["split_test"] == 1


def test_artist_overlap_across_splits_blocks_training():
    data = valid_inputs()
    # Canonical metadata confirms both tracks belong to the same artist.
    data[0][1] = row("track_2", "artist_1", "validation")
    data[1][1] = row("track_2", "artist_1", "validation")
    result = audit(data)
    assert result["training_allowed"] is False
    assert next(c for c in result["checks"] if c["check"] == "artist_disjoint_split")["status"] == "FAIL"


def test_missing_audio_blocks_training():
    data = valid_inputs()
    data[3].pop()
    result = audit(data)
    assert result["training_allowed"] is False
    assert next(c for c in result["checks"] if c["check"] == "verified_real_audio")["status"] == "FAIL"


def test_missing_or_ineligible_license_blocks_training():
    data = valid_inputs()
    data[2][0] = license_row("track_1", category="CC BY-ND", status="REQUIRES_REVIEW")
    result = audit(data)
    assert result["training_allowed"] is False
    assert next(c for c in result["checks"] if c["check"] == "license_eligibility")["status"] == "FAIL"


def test_synthetic_data_never_passes_production_gate():
    result = audit(valid_inputs(), is_synthetic=True)
    assert result["overall"] == "BLOCKED"
    assert result["training_allowed"] is False


def test_missing_data_use_approval_blocks_training():
    result = audit(valid_inputs(), data_use_approved=False)
    assert result["training_allowed"] is False
    assert next(c for c in result["checks"] if c["check"] == "data_use_approval")["status"] == "FAIL"


def test_missing_split_assignment_blocks_training():
    data = valid_inputs()
    data[1].pop()
    result = audit(data)
    assert result["training_allowed"] is False
    assert next(c for c in result["checks"] if c["check"] == "official_split_complete")["status"] == "FAIL"


def test_invalid_audio_hash_or_unverified_audio_blocks_training():
    data = valid_inputs()
    data[3][0] = audio_row("track_1", digest="not-a-hash", verified=False)
    result = audit(data)
    assert result["training_allowed"] is False


@pytest.mark.parametrize("fingerprint", [None, "bad", "g" * 64])
def test_invalid_dataset_fingerprint_blocks_training(fingerprint):
    result = audit(valid_inputs(), dataset_fingerprint=fingerprint)
    assert result["training_allowed"] is False


def test_duplicate_track_assignment_blocks_training():
    data = valid_inputs()
    data[1].append(row("track_1", "artist_1", "train"))
    result = audit(data)
    assert result["training_allowed"] is False


def test_report_contains_aggregate_counts_without_track_identifiers():
    result = audit(valid_inputs())
    serialized = str(result)
    assert "track_1" not in serialized
    assert result["counts"]["metadata_tracks"] == 3


def test_split_artist_id_must_match_canonical_metadata():
    data = valid_inputs()
    data[1][0] = row("track_1", "artist_forged", "train")
    result = audit(data)
    assert result["training_allowed"] is False
    assert result["artist_identity_mismatches"] == 1

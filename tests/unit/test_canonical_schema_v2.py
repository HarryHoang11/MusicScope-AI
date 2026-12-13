"""Focused unit tests for Canonical Schema v2 (31 fields), task validation, and backward compatibility."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
import pytest

from src.data import (
    CANONICAL_SCHEMA_V2_COLUMNS,
    CANONICAL_SCHEMA_V2_FIELDS,
    NEW_FORBIDDEN_MODEL_COLUMNS_V2,
    CanonicalSchemaError,
    InvalidSchemaDefinitionError,
    InvalidTaskTypeError,
    InvalidValidationModeError,
    get_schema_v2_spec_summary,
    inspect_schema_compatibility,
    validate_canonical_v2_dataframe,
    validate_canonical_v2_record,
)
from src.data.adapters.base_adapter import STANDARD_METADATA_COLUMNS
from src.data.canonical_schema_v2 import HOLD_DATASETS, MTG_OFFICIAL_COMMIT_SHA, classify_license_id
from src.feature_extraction.extractor import FEATURE_NAMES

VALID_SHA_A = "a" * 64
VALID_SHA_B = "b" * 64
VALID_META_SHA = "c" * 64


def _make_single_label_record(**overrides: Any) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "track_id": "fma_small::000002",
        "dataset_id": "fma_small",
        "dataset_track_id": "000002",
        "artist_id": "artist_10",
        "album_id": "album_1",
        "audio_path": "000/000002.mp3",
        "audio_sha256": VALID_SHA_A,
        "audio_size_bytes": 1_250_000,
        "duration_seconds": 30.0,
        "sample_rate": 44100,
        "channels": 2,
        "audio_status": "PASS",
        "primary_label": "rock",
        "labels": ["rock"],
        "label_source": "fma_tracks.track.genre_top",
        "taxonomy_version": "fma_small_8_top_genres@v1",
        "label_mapping_version": "native_identity@v1",
        "source_dataset": "FMA Small (Defferrard et al., ISMIR 2017)",
        "dataset_version": "f0df49ffe5f2a6008d7dc83c6915b31835dfe733",
        "source_record_id": "tracks.csv:2",
        "metadata_sha256": VALID_META_SHA,
        "license_id": "CC BY 4.0",
        "license_status": "ELIGIBLE_PERMISSIVE",
        "attribution_required": True,
        "commercial_use_allowed": True,
        "derivatives_allowed": True,
        "redistribution_allowed": False,
        "is_eligible": True,
        "exclusion_reason": None,
        "validation_status": "VALIDATED",
        "provenance_status": "COMPLETE",
    }
    rec.update(overrides)
    return rec


def _make_multi_label_record(**overrides: Any) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "track_id": "mtg_jamendo::track_0000247",
        "dataset_id": "mtg_jamendo",
        "dataset_track_id": "track_0000247",
        "artist_id": "artist_000005",
        "album_id": "album_000033",
        "audio_path": "47/247.mp3",
        "audio_sha256": VALID_SHA_B,
        "audio_size_bytes": 2_400_000,
        "duration_seconds": 85.9,
        "sample_rate": 44100,
        "channels": 2,
        "audio_status": "PASS",
        "primary_label": "pop",
        "labels": ["pop", "rock"],
        "label_source": "mtg.autotagging_tsv",
        "taxonomy_version": "mtg_jamendo_87_genres@cafd8e20c2",
        "label_mapping_version": "native_identity@v1",
        "source_dataset": "MTG-Jamendo Dataset",
        "dataset_version": MTG_OFFICIAL_COMMIT_SHA,
        "source_record_id": "autotagging_genre.tsv:247",
        "metadata_sha256": VALID_META_SHA,
        "license_id": "CC BY-NC-SA 4.0",
        "license_status": "ELIGIBLE_NC_SA",
        "attribution_required": True,
        "commercial_use_allowed": False,
        "derivatives_allowed": True,
        "redistribution_allowed": False,
        "is_eligible": True,
        "exclusion_reason": None,
        "validation_status": "VALIDATED",
        "provenance_status": "COMPLETE",
    }
    rec.update(overrides)
    return rec


def test_schema_v2_31_field_spec_and_leakage_column_coverage() -> None:
    assert len(CANONICAL_SCHEMA_V2_COLUMNS) == 31
    assert set(CANONICAL_SCHEMA_V2_FIELDS) == set(CANONICAL_SCHEMA_V2_COLUMNS)
    summary = get_schema_v2_spec_summary()
    assert summary["total_fields"] == 31
    assert [len(v) for v in summary["groups"].values()] == [5, 7, 5, 10, 4]
    acoustic_lower = {f.lower() for f in FEATURE_NAMES}
    assert NEW_FORBIDDEN_MODEL_COLUMNS_V2.isdisjoint(acoustic_lower)


def test_1_valid_single_label_record_and_dataframe() -> None:
    rec = _make_single_label_record()
    res_rec = validate_canonical_v2_record(rec, task_type="single_label", validation_mode="training")
    assert res_rec.valid is True
    assert res_rec.error_count == 0
    assert res_rec.eligible_record_count == 1

    df = pd.DataFrame([rec])
    res_df = validate_canonical_v2_dataframe(df, task_type="single_label", validation_mode="training")
    assert res_df.valid is True
    assert res_df.valid_record_count == 1


def test_2_valid_multi_label_record_with_and_without_primary_label() -> None:
    rec_with_primary = _make_multi_label_record()
    rec_null_primary = _make_multi_label_record(
        track_id="mtg_jamendo::track_0000248",
        dataset_track_id="track_0000248",
        audio_sha256="d" * 64,
        primary_label=None,
        labels=["ambient", "electronic", "jazz"],
    )
    res = validate_canonical_v2_dataframe(
        pd.DataFrame([rec_with_primary, rec_null_primary]),
        task_type="multi_label",
        validation_mode="training",
    )
    assert res.valid is True
    assert res.valid_record_count == 2
    assert res.eligible_record_count == 2


def test_3_missing_required_identity_fields_and_duplicates() -> None:
    bad_missing = _make_single_label_record(track_id=None, dataset_track_id="")
    res1 = validate_canonical_v2_record(bad_missing, task_type="single_label")
    assert res1.valid is False
    codes1 = {i.error_code for i in res1.errors()}
    assert "MISSING_REQUIRED_FIELD" in codes1
    assert "EMPTY_REQUIRED_FIELD" in codes1

    r1 = _make_single_label_record()
    r2 = _make_single_label_record()
    res_dup = validate_canonical_v2_dataframe(pd.DataFrame([r1, r2]), task_type="single_label")
    assert res_dup.valid is False
    assert "DUPLICATE_TRACK_ID" in res_dup.summary_by_error_code

    no_col = pd.DataFrame([_make_single_label_record()]).drop(columns=["dataset_id"])
    res_col = validate_canonical_v2_dataframe(no_col, task_type="single_label")
    assert res_col.valid is False
    assert res_col.missing_columns == ("dataset_id",)


@pytest.mark.parametrize(
    ("overrides", "field_name"),
    [
        ({"audio_size_bytes": "1250000"}, "audio_size_bytes"),
        ({"audio_size_bytes": True}, "audio_size_bytes"),
        ({"sample_rate": 44100.5}, "sample_rate"),
        ({"duration_seconds": "30.0"}, "duration_seconds"),
        ({"is_eligible": "true"}, "is_eligible"),
        ({"commercial_use_allowed": 1}, "commercial_use_allowed"),
    ],
)
def test_4_invalid_data_types_rejected_without_silent_coercion(overrides: dict[str, Any], field_name: str) -> None:
    rec = _make_single_label_record(**overrides)
    res = validate_canonical_v2_record(rec, task_type="single_label")
    assert res.valid is False
    assert any(i.field_name == field_name and i.error_code == "INVALID_DATA_TYPE" for i in res.errors())


@pytest.mark.parametrize(
    "bad_sha",
    ["not-a-sha", "a" * 63, "A" * 64, "g" * 64, "sha256:" + ("a" * 64)],
)
def test_5_invalid_sha256_rejected(bad_sha: str) -> None:
    rec_audio = _make_single_label_record(audio_sha256=bad_sha)
    res1 = validate_canonical_v2_record(rec_audio, task_type="single_label")
    assert res1.valid is False
    assert any(i.field_name == "audio_sha256" and i.error_code == "INVALID_SHA256_FORMAT" for i in res1.errors())

    rec_meta = _make_single_label_record(metadata_sha256=bad_sha)
    res2 = validate_canonical_v2_record(rec_meta, task_type="single_label")
    assert res2.valid is False
    assert any(i.field_name == "metadata_sha256" and i.error_code == "INVALID_SHA256_FORMAT" for i in res2.errors())


@pytest.mark.parametrize("bad_duration", [-1.5, 0.0, float("inf"), float("-inf")])
def test_6_negative_zero_or_non_finite_audio_duration_rejected(bad_duration: float) -> None:
    rec = _make_single_label_record(duration_seconds=bad_duration)
    res = validate_canonical_v2_record(rec, task_type="single_label")
    assert res.valid is False
    assert any(
        i.field_name == "duration_seconds" and i.error_code in {"INVALID_AUDIO_DURATION", "NON_FINITE_DURATION"}
        for i in res.errors()
    )


@pytest.mark.parametrize("bad_sr", [0, -22050, 500, 1_000_000, 44100.5])
def test_7_invalid_sample_rate_rejected(bad_sr: int | float) -> None:
    rec = _make_single_label_record(sample_rate=bad_sr)
    res = validate_canonical_v2_record(rec, task_type="single_label")
    assert res.valid is False
    assert any(
        i.field_name == "sample_rate" and i.error_code in {"INVALID_SAMPLE_RATE", "INVALID_DATA_TYPE"}
        for i in res.errors()
    )


def test_8_missing_artist_id_policy_enforcement() -> None:
    # GTZAN genuinely lacks artist_id -> valid in POC/strict ONLY when provenance_status is PARTIAL_MISSING_ARTIST_ID
    gtzan_honest = _make_single_label_record(
        track_id="gtzan::blues.00000",
        dataset_id="gtzan",
        dataset_track_id="blues.00000",
        artist_id=None,
        album_id=None,
        audio_path="genres/blues/blues.00000.wav",
        sample_rate=22050,
        channels=1,
        primary_label="blues",
        labels=["blues"],
        label_source="directory_name",
        taxonomy_version="gtzan_10_genres@v1",
        source_dataset="GTZAN Genre Collection",
        dataset_version="b28cc067ff6199bd826f5d1a6931458586d64acae7f44b2e882b7a97af057531",
        source_record_id="genres/blues/blues.00000.wav",
        license_id="UNLICENSED_ACADEMIC_BENCHMARK",
        license_status="RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        attribution_required=True,
        commercial_use_allowed=False,
        derivatives_allowed=False,
        redistribution_allowed=False,
        provenance_status="PARTIAL_MISSING_ARTIST_ID",
    )
    res_gtzan_ok = validate_canonical_v2_record(
        gtzan_honest,
        task_type="single_label",
        validation_mode="strict",
        allow_internal_poc=True,
    )
    assert res_gtzan_ok.valid is True

    # Missing artist_id claiming provenance_status=COMPLETE must fail
    gtzan_bad_complete = dict(gtzan_honest, provenance_status="COMPLETE")
    res_bad_complete = validate_canonical_v2_record(gtzan_bad_complete, task_type="single_label")
    assert res_bad_complete.valid is False
    assert "PROVENANCE_ARTIST_STATUS_MISMATCH" in res_bad_complete.summary_by_error_code

    # Empty string "" or fake "unknown" artist_id is rejected
    gtzan_empty_str = dict(gtzan_honest, artist_id="")
    res_empty_str = validate_canonical_v2_record(gtzan_empty_str, task_type="single_label")
    assert res_empty_str.valid is False
    assert "EMPTY_STRING_ARTIST_ID" in res_empty_str.summary_by_error_code

    # Artist-grouped dataset (fma_small) cannot mark eligible=True when artist_id is missing
    fma_missing_artist = _make_single_label_record(artist_id=None, provenance_status="PARTIAL_MISSING_ARTIST_ID")
    res_fma = validate_canonical_v2_record(fma_missing_artist, task_type="single_label")
    assert res_fma.valid is False
    assert "MISSING_REQUIRED_ARTIST_ID" in res_fma.summary_by_error_code


def test_9_invalid_license_status_and_rights_contradictions() -> None:
    res_enum = validate_canonical_v2_record(
        _make_single_label_record(license_status="CUSTOM_UNSUPPORTED"),
        task_type="single_label",
    )
    assert res_enum.valid is False
    assert "INVALID_LICENSE_STATUS" in res_enum.summary_by_error_code

    # FMA ND license text mapped as ELIGIBLE_PERMISSIVE must be rejected
    res_nd_conflict = validate_canonical_v2_record(
        _make_single_label_record(
            license_id="Attribution-NonCommercial-NoDerivatives 4.0",
            license_status="ELIGIBLE_PERMISSIVE",
        ),
        task_type="single_label",
    )
    assert res_nd_conflict.valid is False
    assert "LICENSE_STATUS_TEXT_CONFLICT" in res_nd_conflict.summary_by_error_code

    # NC license claiming commercial_use_allowed=True rejected
    res_nc = validate_canonical_v2_record(
        _make_multi_label_record(license_status="ELIGIBLE_NC_SA", commercial_use_allowed=True),
        task_type="multi_label",
    )
    assert res_nc.valid is False
    assert "LICENSE_RIGHTS_CONFLICT" in res_nc.summary_by_error_code


def test_10_inconsistent_eligibility_and_exclusion_reason() -> None:
    res_elig_reason = validate_canonical_v2_record(
        _make_single_label_record(is_eligible=True, exclusion_reason="CORRUPT_AUDIO"),
        task_type="single_label",
    )
    assert res_elig_reason.valid is False
    assert "ELIGIBLE_WITH_EXCLUSION_REASON" in res_elig_reason.summary_by_error_code

    res_inelig_none = validate_canonical_v2_record(
        _make_single_label_record(is_eligible=False, exclusion_reason=None),
        task_type="single_label",
    )
    assert res_inelig_none.valid is False
    assert "INELIGIBLE_WITHOUT_EXCLUSION_REASON" in res_inelig_none.summary_by_error_code

    res_bad_audio_elig = validate_canonical_v2_record(
        _make_single_label_record(is_eligible=True, audio_status="MISSING", exclusion_reason=None),
        task_type="single_label",
    )
    assert res_bad_audio_elig.valid is False
    assert "ELIGIBLE_WITHOUT_PASS_AUDIO" in res_bad_audio_elig.summary_by_error_code


def test_11_missing_primary_label_in_single_label_mode() -> None:
    res_none = validate_canonical_v2_record(
        _make_single_label_record(primary_label=None, labels=[]),
        task_type="single_label",
    )
    assert res_none.valid is False
    assert "MISSING_PRIMARY_LABEL" in res_none.summary_by_error_code

    res_blank = validate_canonical_v2_record(
        _make_single_label_record(primary_label="", labels=[]),
        task_type="single_label",
    )
    assert res_blank.valid is False
    assert "MISSING_PRIMARY_LABEL" in res_blank.summary_by_error_code


def test_12_multiple_primary_labels_or_multi_labels_in_single_label_mode() -> None:
    res_delim = validate_canonical_v2_record(
        _make_single_label_record(primary_label="rock|pop", labels=["rock", "pop"]),
        task_type="single_label",
    )
    assert res_delim.valid is False
    assert "MULTIPLE_PRIMARY_LABELS" in res_delim.summary_by_error_code
    assert "MULTIPLE_LABELS_IN_SINGLE_LABEL" in res_delim.summary_by_error_code

    res_multi_list = validate_canonical_v2_record(
        _make_single_label_record(primary_label="rock", labels=["rock", "pop"]),
        task_type="single_label",
    )
    assert res_multi_list.valid is False
    assert "MULTIPLE_LABELS_IN_SINGLE_LABEL" in res_multi_list.summary_by_error_code


def test_13_empty_multi_label_collection_policy() -> None:
    # Strict & training modes must reject empty labels=[]
    empty_eligible = _make_multi_label_record(primary_label=None, labels=[])
    res_strict = validate_canonical_v2_record(empty_eligible, task_type="multi_label", validation_mode="strict")
    assert res_strict.valid is False
    assert "EMPTY_LABEL_COLLECTION" in res_strict.summary_by_error_code

    # Catalog audit mode accepts explicit excluded unlabeled row with WARNING and 0 eligible count
    empty_audit = _make_multi_label_record(
        primary_label=None,
        labels=[],
        is_eligible=False,
        exclusion_reason="EMPTY_LABELS",
        validation_status="INVALID_LABELS",
    )
    res_audit = validate_canonical_v2_record(empty_audit, task_type="multi_label", validation_mode="catalog_audit")
    assert res_audit.valid is True
    assert res_audit.eligible_record_count == 0
    assert res_audit.warning_count >= 1
    assert any(w.error_code == "EMPTY_LABEL_COLLECTION" for w in res_audit.warnings())


def test_14_duplicate_multi_label_values_rejected_before_and_after_normalization() -> None:
    res_exact_dup = validate_canonical_v2_record(
        _make_multi_label_record(labels=["rock", "rock"]),
        task_type="multi_label",
    )
    assert res_exact_dup.valid is False
    assert "DUPLICATE_MULTI_LABELS" in res_exact_dup.summary_by_error_code

    # Case/whitespace collision must still be rejected AFTER explicit normalization
    res_norm_dup = validate_canonical_v2_record(
        _make_multi_label_record(labels=["Rock ", "rock"]),
        task_type="multi_label",
        normalize=True,
    )
    assert res_norm_dup.valid is False
    assert "DUPLICATE_MULTI_LABELS" in res_norm_dup.summary_by_error_code
    assert any(n.field_name == "labels" and n.original_value == ["Rock ", "rock"] for n in res_norm_dup.normalization_log)


def test_15_unknown_taxonomy_label_and_custom_registry() -> None:
    res_unknown = validate_canonical_v2_record(
        _make_single_label_record(primary_label="unknown_polka", labels=["unknown_polka"]),
        task_type="single_label",
    )
    assert res_unknown.valid is False
    assert "UNKNOWN_TAXONOMY_LABEL" in res_unknown.summary_by_error_code

    # Explicit custom closed taxonomy works without hardcoding
    custom_rec = _make_single_label_record(
        taxonomy_version="fma_small_custom@v2",
        primary_label="electronic",
        labels=["electronic"],
    )
    res_custom = validate_canonical_v2_record(
        custom_rec,
        task_type="single_label",
        taxonomy_registry={"fma_small_custom@v2": ["electronic", "folk"]},
    )
    assert res_custom.valid is True


@pytest.mark.parametrize(
    "bad_labels",
    ["rock", None, 123, {"rock": 1}, ["rock", 99], [""]],
)
def test_16_malformed_label_collection_rejected(bad_labels: Any) -> None:
    res = validate_canonical_v2_record(
        _make_multi_label_record(labels=bad_labels),
        task_type="multi_label",
    )
    assert res.valid is False
    assert "MALFORMED_LABEL_COLLECTION" in res.summary_by_error_code


def test_17_historical_record_with_unavailable_provenance_no_fabrication() -> None:
    historical_mtg = _make_multi_label_record(
        audio_path=None,
        audio_sha256=None,
        audio_size_bytes=None,
        duration_seconds=None,
        sample_rate=None,
        channels=None,
        audio_status="MISSING",
        metadata_sha256=None,
        is_eligible=False,
        exclusion_reason="MISSING_AUDIO",
        validation_status="PENDING_AUDIO_CHECK",
        provenance_status="HOLD_UNVERIFIED",
    )
    # Strict & training modes must NOT pass unverified historical provenance
    res_strict = validate_canonical_v2_record(historical_mtg, task_type="multi_label", validation_mode="strict")
    assert res_strict.valid is False
    assert "MISSING_PROVENANCE_DIGEST" in res_strict.summary_by_error_code

    # Catalog audit accepts honest unknown historical provenance with WARNING (no fabrication!)
    res_audit = validate_canonical_v2_record(historical_mtg, task_type="multi_label", validation_mode="catalog_audit")
    assert res_audit.valid is True
    assert res_audit.eligible_record_count == 0
    assert any(w.error_code == "UNAVAILABLE_PROVENANCE" for w in res_audit.warnings())

    # Attempting to claim COMPLETE on missing provenance fails in ALL modes
    false_complete = dict(historical_mtg, provenance_status="COMPLETE")
    res_false = validate_canonical_v2_record(false_complete, task_type="multi_label", validation_mode="catalog_audit")
    assert res_false.valid is False
    assert "UNVERIFIED_PROVENANCE_CLAIMED_COMPLETE" in res_false.summary_by_error_code


def test_18_synthetic_record_cannot_masquerade_as_verified_real_data() -> None:
    synth_a = _make_single_label_record(dataset_id="synthetic", track_id="synthetic::synth_01")
    res_a = validate_canonical_v2_record(synth_a, task_type="single_label")
    assert res_a.valid is False
    assert "SYNTHETIC_RECORD_REJECTED_AS_REAL" in res_a.summary_by_error_code

    synth_b = _make_multi_label_record(
        track_id="mtg_jamendo::synth_track_00001",
        dataset_track_id="synth_track_00001",
        is_synthetic=True,
        data_origin="SYNTHETIC DATA — FOR UI/TESTING ONLY",
    )
    res_b = validate_canonical_v2_record(synth_b, task_type="multi_label")
    assert res_b.valid is False
    assert "SYNTHETIC_RECORD_REJECTED_AS_REAL" in res_b.summary_by_error_code


def test_19_deterministic_validation_and_explicit_mode_exceptions() -> None:
    bad_df = pd.DataFrame(
        [
            _make_single_label_record(audio_sha256="bad", duration_seconds=-3.0, primary_label=None),
            _make_single_label_record(sample_rate=0, is_eligible=False, exclusion_reason=None),
        ]
    )
    res1 = validate_canonical_v2_dataframe(bad_df, task_type="single_label")
    res2 = validate_canonical_v2_dataframe(bad_df, task_type="single_label")
    assert json.dumps(res1.to_dict(), sort_keys=True) == json.dumps(res2.to_dict(), sort_keys=True)

    # Explicit normalization does not mutate caller DataFrame in place
    raw_df = pd.DataFrame([_make_single_label_record(audio_path="000\\000002.mp3", audio_sha256="A" * 64)])
    raw_copy = raw_df.copy(deep=True)
    res_norm = validate_canonical_v2_dataframe(raw_df, task_type="single_label", normalize=True)
    assert res_norm.valid is True
    assert len(res_norm.normalization_log) == 2
    assert raw_df.equals(raw_copy)

    # Unsupported task_type / validation_mode / taxonomy raise explicit exceptions
    with pytest.raises(InvalidTaskTypeError):
        validate_canonical_v2_record(_make_single_label_record(), task_type="regression")
    with pytest.raises(InvalidValidationModeError):
        validate_canonical_v2_record(_make_single_label_record(), task_type="single_label", validation_mode="lenient")
    with pytest.raises(InvalidSchemaDefinitionError):
        validate_canonical_v2_record(
            _make_single_label_record(),
            task_type="single_label",
            taxonomy_registry={"empty_tax@v1": []},
        )


def test_20_backward_compatibility_inspection_non_destructive_and_honest() -> None:
    # Legacy adapter schema (15 cols)
    legacy_df = pd.DataFrame(
        [
            {
                col: (
                    "track_1"
                    if col == "track_id"
                    else ("mtg_jamendo" if col == "dataset_id" else ("rock|pop" if col == "target_labels" else None))
                )
                for col in STANDARD_METADATA_COLUMNS
            }
        ]
    )
    legacy_orig = legacy_df.copy(deep=True)
    rep_legacy = inspect_schema_compatibility(legacy_df)
    assert rep_legacy.detected_schema == "ADAPTER_STANDARD_METADATA_V1"
    assert rep_legacy.compatible_with_v2 is False
    assert rep_legacy.ready_for_v2_training is False
    assert rep_legacy.fabricated_defaults_used is False
    assert rep_legacy.non_destructive is True
    assert "metadata_sha256" in rep_legacy.unavailable_provenance_fields
    assert "audio_sha256" in rep_legacy.unavailable_provenance_fields
    assert legacy_df.equals(legacy_orig)

    # Historical MTG-Jamendo catalog schema (missing duration_seconds values + missing provenance hashes)
    hist_mtg_df = pd.DataFrame(
        [
            {
                "track_id": "track_0000241",
                "artist_id": "artist_000005",
                "album_id": "album_000033",
                "audio_relative_path": "41/241.mp3",
                "duration_seconds": np.nan,
                "genre_tags": "rock",
                "instrument_tags": "",
                "mood_theme_tags": "",
                "license_category": "CC BY-NC-SA",
                "license_status": "APPROVED_NONCOMMERCIAL_RESEARCH",
                "eligibility_decision": "ELIGIBLE",
                "data_origin": "MTG_JAMENDO_OFFICIAL_METADATA",
            }
        ]
    )
    rep_hist = inspect_schema_compatibility(hist_mtg_df)
    assert rep_hist.detected_schema == "MTG_HISTORICAL_CATALOG_V1"
    assert rep_hist.compatible_with_v2 is False
    assert rep_hist.fabricated_defaults_used is False
    assert any("duration_seconds" in w for w in rep_hist.warnings)

    # Synthetic fixture schema rejected as non-migratable
    synth_df = pd.DataFrame(
        [
            {
                "track_id": "synth_track_00000",
                "artist_id": "synth_train_artist_0001",
                "split": "train",
                "genre_tags": "pop",
                "is_synthetic": True,
                "data_origin": "SYNTHETIC DATA — FOR UI/TESTING ONLY",
            }
        ]
    )
    rep_synth = inspect_schema_compatibility(synth_df)
    assert rep_synth.detected_schema == "SYNTHETIC_DEMO_FIXTURE"
    assert rep_synth.is_synthetic is True
    assert rep_synth.migratable_with_explicit_adapter is False
    assert rep_synth.ready_for_v2_training is False

    # Valid complete Schema v2 DataFrame reports compatible & ready
    v2_df = pd.DataFrame([_make_single_label_record()])
    rep_v2 = inspect_schema_compatibility(v2_df)
    assert rep_v2.detected_schema == "CANONICAL_SCHEMA_V2"
    assert rep_v2.compatible_with_v2 is True
    assert rep_v2.ready_for_v2_training is True
    assert rep_v2.missing_v2_columns == ()
    assert isinstance(CanonicalSchemaError("probe"), ValueError)


def test_21_numpy_bool_identity_hardening_high_01() -> None:
    # Both native bool and numpy.bool_ valid flags work identically
    rec_np_ok = _make_single_label_record(
        attribution_required=np.bool_(True),
        commercial_use_allowed=np.bool_(True),
        derivatives_allowed=np.bool_(True),
        redistribution_allowed=np.bool_(False),
        is_eligible=np.bool_(True),
    )
    res_ok = validate_canonical_v2_record(rec_np_ok, task_type="single_label", validation_mode="training")
    assert res_ok.valid is True
    assert res_ok.eligible_record_count == 1

    # Negative: is_synthetic=np.bool_(True) must be rejected cleanly
    for synth_val in (True, np.bool_(True)):
        res_synth = validate_canonical_v2_record(
            _make_single_label_record(is_synthetic=synth_val),
            task_type="single_label",
        )
        assert res_synth.valid is False
        assert "SYNTHETIC_RECORD_REJECTED_AS_REAL" in res_synth.summary_by_error_code

    # is_synthetic=np.bool_(False) on an otherwise real record does not trigger synthetic rejection
    res_not_synth = validate_canonical_v2_record(
        _make_single_label_record(is_synthetic=np.bool_(False)),
        task_type="single_label",
    )
    assert res_not_synth.valid is True

    # Negative: is_eligible=np.bool_(True) with EXCLUDED_ND must fail
    res_nd_np = validate_canonical_v2_record(
        _make_single_label_record(
            license_id="Attribution-NoDerivatives 4.0 International",
            license_status="EXCLUDED_ND",
            derivatives_allowed=np.bool_(False),
            redistribution_allowed=np.bool_(False),
            is_eligible=np.bool_(True),
            exclusion_reason=None,
        ),
        task_type="single_label",
    )
    assert res_nd_np.valid is False
    assert "INELIGIBLE_LICENSE_CONFLICT" in res_nd_np.summary_by_error_code

    # Negative: is_eligible=np.bool_(False) without exclusion reason must fail
    res_inelig_np = validate_canonical_v2_record(
        _make_single_label_record(is_eligible=np.bool_(False), exclusion_reason=None),
        task_type="single_label",
    )
    assert res_inelig_np.valid is False
    assert "INELIGIBLE_WITHOUT_EXCLUSION_REASON" in res_inelig_np.summary_by_error_code

    # Negative: commercial_use_allowed=np.bool_(True) cannot bypass NC restrictions
    res_nc_np = validate_canonical_v2_record(
        _make_multi_label_record(
            license_status="ELIGIBLE_NC_SA",
            commercial_use_allowed=np.bool_(True),
        ),
        task_type="multi_label",
    )
    assert res_nc_np.valid is False
    assert "LICENSE_RIGHTS_CONFLICT" in res_nc_np.summary_by_error_code

    # Negative: derivatives_allowed=np.bool_(True) on ND, redistribution=np.bool_(True) on unclear, attr=np.bool_(False) on CC BY
    res_deriv_np = validate_canonical_v2_record(
        _make_single_label_record(
            license_id="CC BY-ND 4.0",
            license_status="EXCLUDED_ND",
            derivatives_allowed=np.bool_(True),
            redistribution_allowed=np.bool_(False),
            is_eligible=np.bool_(False),
            exclusion_reason="LICENSE_ND_RESTRICTED",
        ),
        task_type="single_label",
    )
    assert res_deriv_np.valid is False

    res_redist_np = validate_canonical_v2_record(
        _make_single_label_record(
            license_id="UNLICENSED_ACADEMIC_BENCHMARK",
            license_status="RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
            commercial_use_allowed=np.bool_(False),
            derivatives_allowed=np.bool_(False),
            redistribution_allowed=np.bool_(True),
            is_eligible=np.bool_(False),
            exclusion_reason="LICENSE_HOLD_OR_UNCLEAR",
        ),
        task_type="single_label",
    )
    assert res_redist_np.valid is False

    res_attr_np = validate_canonical_v2_record(
        _make_single_label_record(attribution_required=np.bool_(False)),
        task_type="single_label",
    )
    assert res_attr_np.valid is False
    assert "LICENSE_ATTRIBUTION_CONFLICT" in res_attr_np.summary_by_error_code


@pytest.mark.parametrize(
    "bad_license",
    [
        "Unknown",
        "Missing",
        "Unspecified",
        "All Rights Reserved",
        "NoDerivs",
        "Attribution-NoDerivs 3.0 France",
        "Art Libre",
        "Sampling+",
        "Sampling Plus",
        "Noncommercial Sampling Plus",
        "Music Sharing",
        "Proprietary Custom License",
    ],
)
def test_22_unverified_and_ambiguous_licenses_fail_closed_high_02(bad_license: str) -> None:
    for target_status in ("ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"):
        res = validate_canonical_v2_record(
            _make_single_label_record(
                license_id=bad_license,
                license_status=target_status,
                commercial_use_allowed=(target_status == "ELIGIBLE_PERMISSIVE"),
            ),
            task_type="single_label",
            validation_mode="strict",
        )
        assert res.valid is False
        assert res.eligible_record_count == 0


def test_23_verified_licenses_distinguished_from_missing_and_unverified_high_02() -> None:
    for cc_perm in (
        "Attribution",
        "Attribution 3.0 United States",
        "Attribution-ShareAlike 3.0 International",
        "Creative Commons Attribution license",
    ):
        res_p = validate_canonical_v2_record(
            _make_single_label_record(license_id=cc_perm, license_status="ELIGIBLE_PERMISSIVE"),
            task_type="single_label",
            validation_mode="training",
        )
        assert res_p.valid is True

    # CC0 / Public Domain validly permit attribution_required=False
    for pd_lic in ("CC0 1.0 Universal", "Public Domain", "Public Domain Mark 1.0"):
        res_pd = validate_canonical_v2_record(
            _make_single_label_record(
                license_id=pd_lic,
                license_status="ELIGIBLE_PERMISSIVE",
                attribution_required=False,
            ),
            task_type="single_label",
            validation_mode="training",
        )
        assert res_pd.valid is True

    # Verified NonCommercial licenses succeed under ELIGIBLE_NC_SA but fail under ELIGIBLE_PERMISSIVE
    for nc_lic in (
        "Attribution-Noncommercial-Share Alike 3.0 United States",
        "Attribution-NonCommercial",
        "Creative Commons Attribution-Non-Commercial-Share-Alike license",
    ):
        ok_nc = validate_canonical_v2_record(
            _make_multi_label_record(license_id=nc_lic, license_status="ELIGIBLE_NC_SA", commercial_use_allowed=False),
            task_type="multi_label",
            validation_mode="training",
        )
        assert ok_nc.valid is True
        bad_perm = validate_canonical_v2_record(
            _make_multi_label_record(license_id=nc_lic, license_status="ELIGIBLE_PERMISSIVE", commercial_use_allowed=False),
            task_type="multi_label",
        )
        assert bad_perm.valid is False


def test_24_research_only_unclear_copyright_poc_restrictions_high_03() -> None:
    def _gtzan_poc(**over: Any) -> dict[str, Any]:
        params: dict[str, Any] = {
            "track_id": "gtzan::blues.00000",
            "dataset_id": "gtzan",
            "dataset_track_id": "blues.00000",
            "artist_id": None,
            "album_id": None,
            "audio_path": "genres/blues/blues.00000.wav",
            "sample_rate": 22050,
            "channels": 1,
            "primary_label": "blues",
            "labels": ["blues"],
            "label_source": "directory_name",
            "taxonomy_version": "gtzan_10_genres@v1",
            "source_dataset": "GTZAN Genre Collection",
            "dataset_version": "b28cc067ff6199bd826f5d1a6931458586d64acae7f44b2e882b7a97af057531",
            "source_record_id": "genres/blues/blues.00000.wav",
            "license_id": "UNLICENSED_ACADEMIC_BENCHMARK",
            "license_status": "RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
            "attribution_required": True,
            "commercial_use_allowed": False,
            "derivatives_allowed": False,
            "redistribution_allowed": False,
            "provenance_status": "PARTIAL_MISSING_ARTIST_ID",
        }
        params.update(over)
        return _make_single_label_record(**params)

    # GTZAN without explicit POC permission MUST fail in both strict and training
    for mode in ("strict", "training"):
        res_no_poc = validate_canonical_v2_record(_gtzan_poc(), task_type="single_label", validation_mode=mode)
        assert res_no_poc.valid is False
        assert "LICENSE_POC_ONLY_NOT_PRODUCTION_ELIGIBLE" in res_no_poc.summary_by_error_code

    # GTZAN with explicit POC permission passes cleanly ONLY with commercial/deriv/redist == False
    res_poc_ok = validate_canonical_v2_record(
        _gtzan_poc(),
        task_type="single_label",
        validation_mode="training",
        allow_internal_poc=True,
    )
    assert res_poc_ok.valid is True
    res_poc_redist = validate_canonical_v2_record(
        _gtzan_poc(redistribution_allowed=True),
        task_type="single_label",
        validation_mode="training",
        allow_internal_poc=True,
    )
    assert res_poc_redist.valid is False

    # FMA & other datasets MUST NEVER use RESEARCH_ONLY_UNCLEAR_COPYRIGHT as eligible even if allow_internal_poc=True
    fma_unclear = _make_single_label_record(
        license_id="UNLICENSED_ACADEMIC_BENCHMARK",
        license_status="RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        commercial_use_allowed=False,
        derivatives_allowed=False,
        redistribution_allowed=False,
    )
    for mode in ("strict", "training"):
        res_fma = validate_canonical_v2_record(
            fma_unclear, task_type="single_label", validation_mode=mode, allow_internal_poc=True
        )
        assert res_fma.valid is False
        assert "UNCLEAR_COPYRIGHT_DATASET_NOT_POC_APPROVED" in res_fma.summary_by_error_code

    mtg_unclear = _make_multi_label_record(
        license_id="UNLICENSED_ACADEMIC_BENCHMARK",
        license_status="RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        commercial_use_allowed=False,
        derivatives_allowed=False,
        redistribution_allowed=False,
    )
    res_mtg = validate_canonical_v2_record(
        mtg_unclear, task_type="multi_label", validation_mode="training", allow_internal_poc=True
    )
    assert res_mtg.valid is False
    assert "UNCLEAR_COPYRIGHT_DATASET_NOT_POC_APPROVED" in res_mtg.summary_by_error_code


def test_25_compatibility_duplicate_columns_no_crash_medium_01() -> None:
    base_df = pd.DataFrame([_make_single_label_record(is_synthetic=False)])

    for dup_col in ("track_id", "is_synthetic", "duration_seconds", "is_eligible"):
        df_dup = pd.concat([base_df, base_df[[dup_col]]], axis=1)
        rep = inspect_schema_compatibility(df_dup)
        assert rep.detected_schema == "INVALID_DUPLICATE_COLUMNS"
        assert rep.compatible_with_v2 is False
        assert rep.ready_for_v2_training is False
        assert any(dup_col in w for w in rep.warnings)

    df_case = base_df.copy()
    df_case["TRACK_ID"] = "fma_small::other"
    rep_case = inspect_schema_compatibility(df_case)
    assert rep_case.detected_schema == "INVALID_DUPLICATE_COLUMNS"
    assert rep_case.compatible_with_v2 is False
    assert rep_case.ready_for_v2_training is False
    assert any("TRACK_ID" in w for w in rep_case.warnings)


def test_26_compatibility_separates_structure_from_training_readiness_medium_02() -> None:
    bad_cases = [
        _make_single_label_record(is_eligible=1),
        _make_single_label_record(duration_seconds=-5.0),
        _make_single_label_record(audio_sha256="bad"),
        _make_single_label_record(dataset_id="synthetic", track_id="synthetic::01"),
        _make_single_label_record(license_id="Unknown", license_status="ELIGIBLE_PERMISSIVE"),
        _make_single_label_record(artist_id=None, provenance_status="COMPLETE"),
    ]
    for rec in bad_cases:
        df_case = pd.DataFrame([rec])
        orig = df_case.copy(deep=True)
        rep = inspect_schema_compatibility(df_case)
        assert rep.compatible_with_v2 is False
        assert rep.ready_for_v2_training is False
        assert rep.non_destructive is True
        assert df_case.equals(orig)

    # Duplicate track_id across two otherwise valid rows is incompatible & not training ready
    r1 = _make_single_label_record()
    r2 = _make_single_label_record()
    rep_dup = inspect_schema_compatibility(pd.DataFrame([r1, r2]))
    assert rep_dup.compatible_with_v2 is False
    assert rep_dup.ready_for_v2_training is False


def test_27_normalization_dataframe_integrity_and_nullable_int_medium_03() -> None:
    # 1. FMA_SMALL and FMA_SMALL::000002 remain consistent under normalize=True
    upper_rec = _make_single_label_record(dataset_id="FMA_SMALL", track_id="FMA_SMALL::000002")
    res_upper = validate_canonical_v2_record(
        upper_rec, task_type="single_label", validation_mode="training", normalize=True
    )
    assert res_upper.valid is True
    assert res_upper.normalized_df is not None
    assert res_upper.normalized_df.iloc[0]["track_id"] == "fma_small::000002"

    # 2. Case/whitespace colliding DataFrame columns MUST fail cleanly
    df_case = pd.DataFrame([_make_single_label_record()])
    df_case["TRACK_ID"] = "fma_small::extra"
    res_case = validate_canonical_v2_dataframe(df_case, task_type="single_label")
    assert res_case.valid is False
    assert "AMBIGUOUS_DUPLICATE_COLUMNS" in res_case.summary_by_error_code

    df_space = pd.DataFrame([_make_single_label_record()])
    df_space[" track_id "] = "fma_small::extra"
    res_space = validate_canonical_v2_dataframe(df_space, task_type="single_label")
    assert res_space.valid is False
    assert "AMBIGUOUS_DUPLICATE_COLUMNS" in res_space.summary_by_error_code

    # 3. Mixed dataset IDs and mixed taxonomy versions rejected
    r_fma_1 = _make_single_label_record()
    r_gtzan_2 = _make_single_label_record(
        track_id="gtzan::blues.00000",
        dataset_id="gtzan",
        dataset_track_id="blues.00000",
        artist_id=None,
        primary_label="blues",
        labels=["blues"],
        taxonomy_version="gtzan_10_genres@v1",
        license_id="UNLICENSED_ACADEMIC_BENCHMARK",
        license_status="RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        commercial_use_allowed=False,
        derivatives_allowed=False,
        redistribution_allowed=False,
        provenance_status="PARTIAL_MISSING_ARTIST_ID",
    )
    res_mixed_ds = validate_canonical_v2_dataframe(
        pd.DataFrame([r_fma_1, r_gtzan_2]),
        task_type="single_label",
        allow_internal_poc=True,
    )
    assert res_mixed_ds.valid is False
    assert "MIXED_DATASETS_IN_DATAFRAME" in res_mixed_ds.summary_by_error_code
    assert "MIXED_TAXONOMY_VERSIONS_IN_DATAFRAME" in res_mixed_ds.summary_by_error_code

    r_fma_tax2 = _make_single_label_record(
        track_id="fma_small::000005",
        dataset_track_id="000005",
        audio_sha256="d" * 64,
        taxonomy_version="fma_small_8_top_genres@v2",
    )
    res_mixed_tax = validate_canonical_v2_dataframe(
        pd.DataFrame([r_fma_1, r_fma_tax2]),
        task_type="single_label",
        taxonomy_registry={"fma_small_8_top_genres@v2": ["rock", "pop"]},
    )
    assert res_mixed_tax.valid is False
    assert "MIXED_TAXONOMY_VERSIONS_IN_DATAFRAME" in res_mixed_tax.summary_by_error_code

    # 4. Float values in nullable integer column [44100.0, None] MUST be rejected
    r_missing_audio = _make_single_label_record(
        track_id="fma_small::000003",
        dataset_track_id="000003",
        audio_path=None,
        audio_sha256=None,
        audio_size_bytes=None,
        duration_seconds=None,
        sample_rate=None,
        channels=None,
        audio_status="MISSING",
        is_eligible=False,
        exclusion_reason="MISSING_AUDIO",
        validation_status="INVALID_AUDIO",
        provenance_status="PARTIAL_MISSING_AUDIO_HASH",
    )
    df_float_sr = pd.DataFrame([_make_single_label_record(sample_rate=44100.0), r_missing_audio])
    res_float_sr = validate_canonical_v2_dataframe(df_float_sr, task_type="single_label")
    assert res_float_sr.valid is False
    assert "INVALID_DATA_TYPE" in res_float_sr.summary_by_error_code

    # 5. Valid Pandas nullable Int64 columns MUST pass
    df_int64 = pd.DataFrame([_make_single_label_record(), r_missing_audio])
    df_int64["sample_rate"] = pd.Series([44100, pd.NA], dtype="Int64")
    df_int64["channels"] = pd.Series([2, pd.NA], dtype="Int64")
    df_int64["audio_size_bytes"] = pd.Series([1_250_000, pd.NA], dtype="Int64")
    res_int64 = validate_canonical_v2_dataframe(df_int64, task_type="single_label")
    assert res_int64.valid is True
    assert res_int64.valid_record_count == 2
    assert res_int64.eligible_record_count == 1


@pytest.mark.parametrize(
    "bad_artist",
    ["0", "-1", "missing", "undefined", "not available", "unknown", "N/A", ""],
)
def test_28_artist_placeholder_tokens_rejected_low_01(bad_artist: str) -> None:
    res = validate_canonical_v2_record(
        _make_single_label_record(artist_id=bad_artist),
        task_type="single_label",
    )
    assert res.valid is False
    assert res.summary_by_error_code.keys() & {"FABRICATED_ARTIST_ID", "EMPTY_STRING_ARTIST_ID"}


@pytest.mark.parametrize(
    "spoof_cc",
    [
        "CC BY 4.0 (ND)",
        "Attribution 4.0 (ND)",
        "CC BY 4.0 Commercial Forbidden",
        "CC BY 4.0 - Unknown Terms",
        "CC BY 4.0 Unverified Draft",
        "Attribution 3.0 Custom Research Only",
        "Attribution 99.9 Fake Version (Restrictions Apply)",
        "Attribution 4.0 - No Redistribution",
        "CC BY 4.0 Arbitrary Extra Text",
        "https://example.com/licenses/by/4.0/",
    ],
)
def test_29_cc_suffix_wildcard_and_nd_word_bypasses_blocked_err001(spoof_cc: str) -> None:
    res = validate_canonical_v2_record(
        _make_single_label_record(license_id=spoof_cc, license_status="ELIGIBLE_PERMISSIVE"),
        task_type="single_label",
        validation_mode="training",
    )
    assert res.valid is False
    assert res.eligible_record_count == 0
    rep = inspect_schema_compatibility(
        pd.DataFrame([_make_single_label_record(license_id=spoof_cc, license_status="ELIGIBLE_PERMISSIVE")])
    )
    assert rep.ready_for_v2_training is False

    res_nc = validate_canonical_v2_record(
        _make_multi_label_record(
            license_id="CC BY-NC-SA 4.0 (Draft - Unverified)",
            license_status="ELIGIBLE_NC_SA",
        ),
        task_type="multi_label",
        validation_mode="training",
    )
    assert res_nc.valid is False
    assert classify_license_id("http://creativecommons.org/licenses/by/3.0/") == "VERIFIED_CC_PERMISSIVE"
    assert classify_license_id("http://creativecommons.org/licenses/by-nd/3.0/") == "EXPLICIT_ND_RESTRICTED"


@pytest.mark.parametrize(
    ("extra_col", "extra_val"),
    [
        ("IS_SYNTHETIC", True),
        (" Is_Synthetic ", np.bool_(True)),
        ("DATA_ORIGIN", "SYNTHETIC DATA — DEMO"),
    ],
)
def test_30_extra_column_case_whitespace_synthetic_blocked_err002(extra_col: str, extra_val: Any) -> None:
    df = pd.DataFrame([_make_single_label_record()]).assign(**{extra_col: extra_val})
    res = validate_canonical_v2_dataframe(df, task_type="single_label", validation_mode="training")
    assert res.valid is False
    assert res.eligible_record_count == 0
    assert "SYNTHETIC_RECORD_REJECTED_AS_REAL" in res.summary_by_error_code

    rep = inspect_schema_compatibility(df)
    assert rep.is_synthetic is True
    assert rep.detected_schema == "SYNTHETIC_DEMO_FIXTURE"
    assert rep.compatible_with_v2 is False
    assert rep.ready_for_v2_training is False


def test_31_schema_error_zeroes_eligible_record_count_err003() -> None:
    base = pd.DataFrame([_make_single_label_record()])
    df_dup = pd.concat([base, base[["track_id"]]], axis=1)
    res_dup = validate_canonical_v2_dataframe(df_dup, task_type="single_label", validation_mode="training")
    assert res_dup.valid is False
    assert res_dup.valid_record_count == 0
    assert res_dup.eligible_record_count == 0

    gtz_row = _make_single_label_record(
        track_id="gtzan::blues.00000",
        dataset_id="gtzan",
        dataset_track_id="blues.00000",
        artist_id=None,
        primary_label="blues",
        labels=["blues"],
        taxonomy_version="gtzan_10_genres@v1",
        license_id="UNLICENSED_ACADEMIC_BENCHMARK",
        license_status="RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        commercial_use_allowed=False,
        derivatives_allowed=False,
        redistribution_allowed=False,
        provenance_status="PARTIAL_MISSING_ARTIST_ID",
    )
    res_mix = validate_canonical_v2_dataframe(
        pd.DataFrame([_make_single_label_record(), gtz_row]),
        task_type="single_label",
        allow_internal_poc=True,
        require_single_dataset=True,
    )
    assert res_mix.valid is False
    assert res_mix.valid_record_count == 0
    assert res_mix.eligible_record_count == 0


def test_32_held_dataset_and_permissive_nc_rights_flags_err004() -> None:
    assert "magnatagatune" in HOLD_DATASETS
    mtt_rec = _make_multi_label_record(
        track_id="magnatagatune::100",
        dataset_id="magnatagatune",
        dataset_track_id="100",
        artist_id="mtt_art_0123456789ab",
        sample_rate=16000,
        channels=1,
        primary_label=None,
        labels=["guitar", "rock"],
        label_source="magnatagatune.annotations_final",
        taxonomy_version="magnatagatune_188_tags@v1",
        source_dataset="MagnaTagATune",
        dataset_version="mtt_v1",
        source_record_id="annotations_final.csv:100",
        license_id="CC BY-NC-SA 3.0",
        license_status="ELIGIBLE_NC_SA",
    )
    res_hold = validate_canonical_v2_record(mtt_rec, task_type="multi_label", validation_mode="training")
    assert res_hold.valid is False
    assert "DATASET_ON_HOLD_CANNOT_BE_ELIGIBLE" in res_hold.summary_by_error_code

    rep_hold = inspect_schema_compatibility(pd.DataFrame([mtt_rec]))
    assert rep_hold.compatible_with_v2 is False
    assert rep_hold.ready_for_v2_training is False

    # Auditable excluded row for held dataset still passes catalog_audit honestly
    mtt_excluded = dict(mtt_rec, is_eligible=False, exclusion_reason="LICENSE_HOLD_OR_UNCLEAR")
    res_audit = validate_canonical_v2_record(mtt_excluded, task_type="multi_label", validation_mode="catalog_audit")
    assert res_audit.valid is True
    assert res_audit.eligible_record_count == 0

    # ELIGIBLE_PERMISSIVE requires commercial_use_allowed & derivatives_allowed; ELIGIBLE_NC_SA forbids unrestricted redistribution
    assert validate_canonical_v2_record(
        _make_single_label_record(derivatives_allowed=False), task_type="single_label"
    ).valid is False
    assert validate_canonical_v2_record(
        _make_multi_label_record(redistribution_allowed=True), task_type="multi_label"
    ).valid is False

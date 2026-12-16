"""Canonical Schema v2 (31 fields), deterministic validation, and legacy compatibility inspection.

Implements the Phase 2A.7.4 Canonical Schema v2 design without mutating legacy metadata,
adapters, training pipelines, or fabricating missing identity, audio, license, or provenance data.
"""

from __future__ import annotations

import math
import re
from collections.abc import Collection, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import PurePosixPath
from typing import Any, Literal

import numpy as np
import pandas as pd

CANONICAL_SCHEMA_VERSION = "2.0.0"

IDENTITY_FIELDS: tuple[str, ...] = (
    "track_id",
    "dataset_id",
    "dataset_track_id",
    "artist_id",
    "album_id",
)

AUDIO_FIELDS: tuple[str, ...] = (
    "audio_path",
    "audio_sha256",
    "audio_size_bytes",
    "duration_seconds",
    "sample_rate",
    "channels",
    "audio_status",
)

LABEL_FIELDS: tuple[str, ...] = (
    "primary_label",
    "labels",
    "label_source",
    "taxonomy_version",
    "label_mapping_version",
)

PROVENANCE_RIGHTS_FIELDS: tuple[str, ...] = (
    "source_dataset",
    "dataset_version",
    "source_record_id",
    "metadata_sha256",
    "license_id",
    "license_status",
    "attribution_required",
    "commercial_use_allowed",
    "derivatives_allowed",
    "redistribution_allowed",
)

ELIGIBILITY_AUDIT_FIELDS: tuple[str, ...] = (
    "is_eligible",
    "exclusion_reason",
    "validation_status",
    "provenance_status",
)

CANONICAL_SCHEMA_V2_COLUMNS: tuple[str, ...] = (
    IDENTITY_FIELDS
    + AUDIO_FIELDS
    + LABEL_FIELDS
    + PROVENANCE_RIGHTS_FIELDS
    + ELIGIBILITY_AUDIT_FIELDS
)

assert len(CANONICAL_SCHEMA_V2_COLUMNS) == 31
assert len(set(CANONICAL_SCHEMA_V2_COLUMNS)) == 31

# New Schema v2 metadata/provenance columns reserved for Phase 2B.2+ FORBIDDEN_MODEL_COLUMNS merge.
NEW_FORBIDDEN_MODEL_COLUMNS_V2: frozenset[str] = frozenset(
    col.lower() for col in CANONICAL_SCHEMA_V2_COLUMNS
)

SUPPORTED_DATASET_IDS: frozenset[str] = frozenset(
    {"mtg_jamendo", "gtzan", "fma_small", "magnatagatune"}
)
DATASET_TASK_TYPES: dict[str, str] = {
    "mtg_jamendo": "multi_label",
    "magnatagatune": "multi_label",
    "gtzan": "single_label",
    "fma_small": "single_label",
}
DATASET_ARTIST_POLICY: dict[str, str] = {
    "mtg_jamendo": "required",
    "magnatagatune": "required",
    "fma_small": "required",
    "gtzan": "unavailable_upstream",
}

SUPPORTED_TASK_TYPES: frozenset[str] = frozenset({"single_label", "multi_label"})
SUPPORTED_VALIDATION_MODES: frozenset[str] = frozenset(
    {"strict", "catalog_audit", "training"}
)

AUDIO_STATUS_VALUES: frozenset[str] = frozenset(
    {
        "PASS",
        "MISSING",
        "FAIL_EMPTY",
        "FAIL_CHECKSUM",
        "FAIL_SOUNDFILE_DECODE",
        "FAIL_LIBROSA_DECODE",
        "FAIL_NAN_INF",
        "FAIL_TRUNCATED",
        "UNVERIFIED",
    }
)
LICENSE_STATUS_VALUES: frozenset[str] = frozenset(
    {
        "ELIGIBLE_PERMISSIVE",
        "ELIGIBLE_NC_SA",
        "EXCLUDED_ND",
        "EXCLUDED_UNKNOWN_OR_OTHER",
        "RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        "RIGHTS_CONFLICT_HOLD",
    }
)
TRAINING_ELIGIBLE_LICENSE_STATUSES: frozenset[str] = frozenset(
    {"ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"}
)
NON_ELIGIBLE_LICENSE_STATUSES: frozenset[str] = frozenset(
    {"EXCLUDED_ND", "EXCLUDED_UNKNOWN_OR_OTHER", "RIGHTS_CONFLICT_HOLD"}
)
VALIDATION_STATUS_VALUES: frozenset[str] = frozenset(
    {
        "VALIDATED",
        "INVALID_METADATA",
        "INVALID_AUDIO",
        "INVALID_LABELS",
        "PENDING_AUDIO_CHECK",
    }
)
PROVENANCE_STATUS_VALUES: frozenset[str] = frozenset(
    {
        "COMPLETE",
        "PARTIAL_MISSING_ARTIST_ID",
        "PARTIAL_MISSING_AUDIO_HASH",
        "HOLD_UNVERIFIED",
    }
)
KNOWN_EXCLUSION_REASONS: frozenset[str] = frozenset(
    {
        "CORRUPT_AUDIO",
        "MISSING_AUDIO",
        "EMPTY_LABELS",
        "AMBIGUOUS_MULTI_LABEL_FOR_SINGLE_TASK",
        "LICENSE_ND_RESTRICTED",
        "LICENSE_HOLD_OR_UNCLEAR",
        "EXACT_SHA_DUPLICATE",
        "CROSS_SPLIT_EXACT_DUPLICATE",
        "CONFLICTING_LABEL_SHA",
        "SHORT_DURATION",
        "MISSING_ARTIST_ID",
        "INVALID_METADATA",
        "UNKNOWN_TAXONOMY_LABEL",
    }
)

MTG_OFFICIAL_COMMIT_SHA = "cafd8e20c265ed84f1e61f1c875327971f43a62f"
MTG_SHORT_COMMIT_SHA = "cafd8e20c2"
INTERNAL_POC_ELIGIBLE_DATASETS: frozenset[str] = frozenset({"gtzan"})
HOLD_DATASETS: frozenset[str] = frozenset({"magnatagatune"})

MIN_SAMPLE_RATE_HZ = 8000
MAX_SAMPLE_RATE_HZ = 384000
MAX_AUDIO_CHANNELS = 16

SHA256_LOWER_RE = re.compile(r"^[0-9a-f]{64}$")
SHA256_ANYCASE_RE = re.compile(r"^[0-9a-fA-F]{64}$")
TAXONOMY_VERSION_RE = re.compile(r"^[a-z0-9_]+@[A-Za-z0-9._-]+$")
MAPPING_VERSION_RE = re.compile(r"^[a-z0-9_]+@[A-Za-z0-9._-]+$")
COMPOUND_LABEL_DELIM_RE = re.compile(r"[|;,]")

PLACEHOLDER_VERSIONS: frozenset[str] = frozenset(
    {"", "unknown", "tbd", "none", "null", "na", "n/a", "latest", "unverified"}
)
FAKE_IDENTITY_TOKENS: frozenset[str] = frozenset(
    {
        "0",
        "-1",
        "unknown",
        "none",
        "null",
        "na",
        "n/a",
        "anon",
        "anonymous",
        "missing",
        "undefined",
        "not available",
        "unavailable",
        "tbd",
    }
)
SYNTHETIC_MARKERS: tuple[str, ...] = ("synthetic", "synth_track_", "ui/testing only")

MISSING_OR_UNKNOWN_LICENSE_TOKENS: frozenset[str] = frozenset(
    {
        "",
        "unknown",
        "missing",
        "unspecified",
        "none",
        "null",
        "na",
        "n/a",
        "tbd",
        "cc-unknown",
        "no license",
        "unavailable",
        "not available",
    }
)
ND_LICENSE_MARKERS: tuple[str, ...] = (
    "no-deriv",
    "noderiv",
    "no deriv",
    "no_deriv",
    "-nd",
    "by-nd",
    "music sharing",
    "sa-nd",
)
_ND_WORD_RE = re.compile(r"\bnd\b")
AMBIGUOUS_OR_RESTRICTED_OTHER_MARKERS: tuple[str, ...] = (
    "all rights reserved",
    "proprietary",
    "art libre",
    "sampling+",
    "sampling plus",
    "noncommercial sampling",
)
_UNVERIFIED_CAVEAT_RE = re.compile(
    r"\b(?:unknown|unverified|unspecified|draft|forbidden|restrict(?:ed|ions)?|fake|custom)\b"
    r"|\bno\s+redistribution\b|\bresearch\s+only\b|\bcommercial\s+forbidden\b"
)
UNCLEAR_COPYRIGHT_MARKERS: tuple[str, ...] = (
    "unlicensed",
    "unclear copyright",
    "academic benchmark",
)
HOLD_CONFLICT_LICENSE_MARKERS: tuple[str, ...] = (
    "magnatune",
    "tagatune",
)
_CC_VERSION_PATTERN = r"(?:1\.0|2\.0|2\.1|2\.5|3\.0|4\.0)"
_CC_JURISDICTION_PATTERN = (
    r"(?:international|generic|unported|united\s+states|"
    r"uk:\s*england(?:\s*&\s*wales)?|uk:\s*scotland|"
    r"argentina|australia|austria|belgium|brazil|bulgaria|canada|chile|china|"
    r"colombia|croatia|czech\s+republic|denmark|finland|france|germany|greece|"
    r"hong\s+kong|hungary|india|ireland|israel|italy|japan|malaysia|mexico|"
    r"netherlands|new\s+zealand|norway|peru|philippines|poland|portugal|"
    r"puerto\s+rico|romania|serbia|singapore|slovenia|south\s+africa|south\s+korea|"
    r"spain|sweden|switzerland|taiwan|thailand|vietnam)"
)
_CC_OPT_SUFFIX = (
    rf"(?:\s+{_CC_VERSION_PATTERN}(?:\s+{_CC_JURISDICTION_PATTERN})?"
    r"(?:\s+\(will\s+not\s+appear\s+in\s+vimeo\s+music\s+store\))?)?"
)
_CC_PERMISSIVE_RE = re.compile(
    rf"^(?:creative\s+commons\s+)?(?:cc[\s-]+by(?:[\s-]+sa)?|attribution(?:[\s-]+share[\s-]?alike)?)"
    rf"{_CC_OPT_SUFFIX}(?:\s+license)?$"
)
_CC_NC_RE = re.compile(
    rf"^(?:creative\s+commons\s+)?(?:cc[\s-]+by[\s-]+nc(?:[\s-]+sa)?|attribution[\s-]+non[\s-]?commercial(?:[\s-]+share[\s-]?alike)?)"
    rf"{_CC_OPT_SUFFIX}(?:\s+license)?$"
)
_CC0_OR_PD_RE = re.compile(
    r"^(?:cc0(?:\s+1\.0(?:\s+universal)?)?|creative\s+commons\s+zero|public\s+domain(?:\s+mark\s+1\.0)?)$"
)
_CC_URL_PERMISSIVE_RE = re.compile(
    rf"^https?://creativecommons\.org/licenses/by(?:-sa)?/{_CC_VERSION_PATTERN}(?:/[a-z]{{2}})?/?$"
)
_CC_URL_NC_RE = re.compile(
    rf"^https?://creativecommons\.org/licenses/by-nc(?:-sa)?/{_CC_VERSION_PATTERN}(?:/[a-z]{{2}})?/?$"
)

# Canonical vocabularies grounded verbatim in MusicScope AI dataset definitions.
GTZAN_10_GENRES: frozenset[str] = frozenset(
    {
        "blues",
        "classical",
        "country",
        "disco",
        "hiphop",
        "jazz",
        "metal",
        "pop",
        "reggae",
        "rock",
    }
)
FMA_SMALL_8_TOP_GENRES: frozenset[str] = frozenset(
    {
        "electronic",
        "experimental",
        "folk",
        "hip-hop",
        "instrumental",
        "international",
        "pop",
        "rock",
    }
)
MTG_JAMENDO_GENRE_TAGS: frozenset[str] = frozenset(
    {
        "60s", "70s", "80s", "90s", "acidjazz", "african", "alternative", "alternativerock",
        "ambient", "atmospheric", "blues", "bluesrock", "bossanova", "breakbeat", "celtic",
        "chanson", "chillout", "choir", "classical", "classicrock", "club", "contemporary",
        "country", "dance", "darkambient", "darkwave", "deephouse", "disco", "downtempo",
        "drumnbass", "dub", "dubstep", "easylistening", "edm", "electronic", "electronica",
        "electropop", "ethnicrock", "ethno", "eurodance", "experimental", "folk", "funk",
        "fusion", "gothic", "groove", "grunge", "hard", "hardrock", "heavymetal", "hiphop",
        "house", "idm", "improvisation", "indie", "industrial", "instrumentalpop",
        "instrumentalrock", "jazz", "jazzfunk", "jazzfusion", "latin", "lounge", "medieval",
        "metal", "minimal", "newage", "newwave", "orchestral", "oriental", "pop", "popfolk",
        "poprock", "postrock", "progressive", "psychedelic", "punkrock", "rap", "reggae",
        "rnb", "rock", "rocknroll", "singersongwriter", "ska", "soul", "soundtrack", "swing",
        "symphonic", "synthpop", "techno", "trance", "tribal", "triphop", "world", "worldfusion",
    }
)
MAGNATAGATUNE_188_TAGS: frozenset[str] = frozenset(
    {
        "acoustic", "acoustic guitar", "airy", "ambient", "arabic", "banjo", "baroque", "bass",
        "beat", "beats", "bells", "birds", "blues", "bongos", "calm", "cello", "celtic",
        "chant", "chanting", "chimes", "choir", "choral", "chorus", "clapping", "clarinet",
        "clasical", "classic", "classical", "classical guitar", "country", "dance", "dark",
        "deep", "different", "disco", "drone", "drum", "drums", "duet", "eastern", "echo",
        "eerie", "electric", "electric guitar", "electro", "electronic", "electronica",
        "english", "fast", "fast beat", "female", "female opera", "female singer",
        "female singing", "female vocal", "female vocals", "female voice", "fiddle", "flute",
        "flutes", "folk", "foreign", "funk", "funky", "girl", "guitar", "guitars", "happy",
        "hard", "hard rock", "harp", "harpsichord", "harpsicord", "heavy", "heavy metal",
        "hip hop", "horn", "horns", "house", "india", "indian", "industrial", "instrumental",
        "irish", "jazz", "jazzy", "jungle", "keyboard", "light", "lol", "loud", "low", "lute",
        "male", "male opera", "male singer", "male vocal", "male vocals", "male voice", "man",
        "man singing", "medieval", "mellow", "men", "metal", "middle eastern", "modern",
        "monks", "new age", "no beat", "no drums", "no flute", "no guitar", "no piano",
        "no singer", "no singing", "no strings", "no violin", "no vocal", "no vocals",
        "no voice", "no voices", "noise", "not classical", "not english", "not opera",
        "not rock", "oboe", "old", "opera", "operatic", "orchestra", "orchestral", "organ",
        "oriental", "percussion", "piano", "piano solo", "plucking", "pop", "punk", "quick",
        "quiet", "rap", "reggae", "repetitive", "rock", "sad", "sax", "scary", "silence",
        "singer", "singing", "sitar", "slow", "soft", "soft rock", "solo", "soprano", "space",
        "spacey", "spanish", "strange", "string", "strings", "synth", "synthesizer",
        "talking", "techno", "trance", "tribal", "trumpet", "upbeat", "viola", "violin",
        "violins", "vocal", "vocals", "voice", "voices", "water", "weird", "wind", "woman",
        "woman singing", "women", "woodwind", "world",
    }
)

BUILTIN_TAXONOMIES: dict[str, frozenset[str]] = {
    "gtzan_10_genres": GTZAN_10_GENRES,
    "fma_small_8_top_genres": FMA_SMALL_8_TOP_GENRES,
    "mtg_jamendo_87_genres": MTG_JAMENDO_GENRE_TAGS,
    "mtg_jamendo_95_genres": MTG_JAMENDO_GENRE_TAGS,
    "magnatagatune_188_tags": MAGNATAGATUNE_188_TAGS,
    "magnatagatune_188_tags_top50": MAGNATAGATUNE_188_TAGS,
    "magnatagatune_top50_tags": MAGNATAGATUNE_188_TAGS,
}

# Legacy schema signatures used strictly for non-destructive read-only compatibility checks.
LEGACY_ADAPTER_V1_COLUMNS: frozenset[str] = frozenset(
    {
        "track_id",
        "dataset_id",
        "artist_id",
        "artist_name",
        "title",
        "audio_path",
        "duration_seconds",
        "task_type",
        "taxonomy_name",
        "target_labels",
        "primary_label",
        "split",
        "license_info",
        "is_corrupted",
        "corruption_reason",
    }
)
LEGACY_MTG_CATALOG_COLUMNS: frozenset[str] = frozenset(
    {
        "track_id",
        "artist_id",
        "album_id",
        "audio_relative_path",
        "duration_seconds",
        "genre_tags",
        "instrument_tags",
        "mood_theme_tags",
        "license_category",
        "license_status",
        "eligibility_decision",
        "data_origin",
    }
)
LEGACY_TO_V2_FIELD_MAP: dict[str, tuple[str, str]] = {
    "track_id": ("dataset_track_id, track_id", "Prefix with <dataset_id>:: for unique v2 track_id."),
    "artist_id": ("artist_id", "Empty strings must map to None and flag PARTIAL_MISSING_ARTIST_ID."),
    "audio_path": ("audio_path", "POSIX normalize path relative to dataset root; verify existence."),
    "audio_relative_path": ("audio_path", "MTG catalog relative path; requires local audio verification."),
    "duration_seconds": ("duration_seconds", "Retain finite decoded/metadata value; never fabricate 30.0s."),
    "target_labels": ("labels", "Split delimited tokens explicitly into list[str]; preserve empty []."),
    "genre_tags": ("labels", "Split pipe-separated MTG tags explicitly into list[str]."),
    "primary_label": ("primary_label", "Must match single-label target; never silently flatten multi-label."),
    "taxonomy_name": ("taxonomy_version", "Append explicit semantic/commit suffix (e.g., @v1)."),
    "license_info": ("license_id, license_status, rights booleans", "Preserve raw text in license_id; map rights conservatively."),
    "license_category": ("license_id", "Preserve upstream CC category cleanly in license_id."),
    "eligibility_decision": ("is_eligible", "Combine with verified PASS audio before setting True."),
    "split": ("split_assignments (external)", "Decoupled out of Schema v2 into post-dedup SplitManager."),
    "is_corrupted": ("audio_status, validation_status", "Map failures deterministically without deleting rows."),
    "corruption_reason": ("audio_status, exclusion_reason", "Map decoder codes cleanly into v2 enums."),
}


class CanonicalSchemaError(ValueError):
    """Base error for invalid Canonical Schema v2 definitions or validator arguments."""


class InvalidTaskTypeError(CanonicalSchemaError):
    """Raised when an unsupported classification task_type is supplied."""


class InvalidValidationModeError(CanonicalSchemaError):
    """Raised when an unsupported validation_mode is requested."""


class InvalidSchemaDefinitionError(CanonicalSchemaError):
    """Raised when custom taxonomy or schema specification definitions are invalid."""


@dataclass(frozen=True)
class SchemaFieldSpec:
    """Authoritative field metadata matching PHASE_2A7_4_CANONICAL_SCHEMA_V2.md."""

    name: str
    group: str
    logical_type: str
    nullable: bool
    allowed_values: frozenset[str] | None
    constraints: tuple[str, ...]
    normalization_rule: str
    error_behavior: str

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["allowed_values"] = sorted(self.allowed_values) if self.allowed_values is not None else None
        payload["constraints"] = list(self.constraints)
        return payload


def _build_field_specs() -> dict[str, SchemaFieldSpec]:
    specs = [
        # Group A — Identity (5)
        SchemaFieldSpec("track_id", "identity", "string", False, None, ("non_empty", "unique", "equals <dataset_id>::<dataset_track_id>"), "trim_if_requested", "ERROR on null, duplicate, or prefix mismatch"),
        SchemaFieldSpec("dataset_id", "identity", "string", False, SUPPORTED_DATASET_IDS, ("enum_member", "single_dataset_consistency_optional"), "strip_lower", "ERROR on unsupported or synthetic ID"),
        SchemaFieldSpec("dataset_track_id", "identity", "string", False, None, ("non_empty", "matches track_id suffix"), "strip", "ERROR on null, empty, or mismatch with track_id"),
        SchemaFieldSpec("artist_id", "identity", "string", True, None, ("nullable_only_when_absent", "no_empty_string_or_placeholder"), "empty_to_none_when_explicit", "ERROR on empty/placeholder string or COMPLETE status when null"),
        SchemaFieldSpec("album_id", "identity", "string", True, None, ("nullable", "non_empty_if_present"), "empty_to_none_when_explicit", "ERROR on empty string"),
        # Group B — Audio (7)
        SchemaFieldSpec("audio_path", "audio", "string", True, None, ("posix_relative_no_parent_escape", "no_appledouble_sidecar", "required_when_audio_PASS"), "backslash_to_posix", "ERROR on '..', '._*', bad type, or missing path when PASS"),
        SchemaFieldSpec("audio_sha256", "audio", "string", True, None, ("hex_64_lowercase_if_present", "required_when_audio_PASS"), "strip_lower", "ERROR on bad hex digest or missing digest when PASS"),
        SchemaFieldSpec("audio_size_bytes", "audio", "Int64", True, None, ("non_bool_int", "ge_0", "gt_0_when_audio_PASS"), "none", "ERROR on bool, float, negative int, or 0 bytes with PASS"),
        SchemaFieldSpec("duration_seconds", "audio", "Float64", True, None, ("non_bool_finite_float", "gt_0", "never_fabricated"), "none", "ERROR on bool, non-numeric, <= 0, NaN/Inf"),
        SchemaFieldSpec("sample_rate", "audio", "Int64", True, None, ("non_bool_int", f"in [{MIN_SAMPLE_RATE_HZ}, {MAX_SAMPLE_RATE_HZ}]", "required_when_audio_PASS"), "none", "ERROR on bool, float, <= 0, out-of-range Hz, or null when PASS"),
        SchemaFieldSpec("channels", "audio", "Int64", True, None, ("non_bool_int", f"in [1, {MAX_AUDIO_CHANNELS}]", "required_when_audio_PASS"), "none", "ERROR on bool, <= 0, out-of-range, or null when PASS"),
        SchemaFieldSpec("audio_status", "audio", "string", False, AUDIO_STATUS_VALUES, ("enum_member", "must_be_PASS_when_is_eligible"), "strip_upper", "ERROR on unknown enum or PASS claim when audio invalid"),
        # Group C — Labels (5)
        SchemaFieldSpec("primary_label", "labels", "string", True, None, ("non_compound", "required_in_single_label", "member_of_labels_when_non_null"), "strip_lower", "ERROR on missing in single_label, compound delimiters, or mismatch with labels"),
        SchemaFieldSpec("labels", "labels", "list<string>", False, None, ("collection_not_str", "string_elements", "no_duplicates", "taxonomy_member"), "strip_lower_list", "ERROR on non-collection/string, empty in strict/training, duplicates, or unknown label"),
        SchemaFieldSpec("label_source", "labels", "string", False, None, ("non_empty",), "strip", "ERROR on null or empty string"),
        SchemaFieldSpec("taxonomy_version", "labels", "string", False, None, ("format <name>@<ver>", "matches dataset_id", "registered_vocab"), "strip", "ERROR on invalid format, unregistered version, or dataset mismatch"),
        SchemaFieldSpec("label_mapping_version", "labels", "string", False, None, ("format <name>@<ver>",), "strip", "ERROR on null, empty, or unversioned string"),
        # Group D — Provenance & Rights (10)
        SchemaFieldSpec("source_dataset", "provenance_rights", "string", False, None, ("non_empty", "no_synthetic_markers"), "strip", "ERROR on null, empty, or synthetic fixture marker"),
        SchemaFieldSpec("dataset_version", "provenance_rights", "string", False, None, ("non_empty", "no_placeholder", "no_mtg_commit_on_non_mtg"), "strip", "ERROR on placeholder or MTG commit contamination"),
        SchemaFieldSpec("source_record_id", "provenance_rights", "string", False, None, ("non_empty",), "strip", "ERROR on null or empty"),
        SchemaFieldSpec("metadata_sha256", "provenance_rights", "string", False, None, ("hex_64_lowercase",), "strip_lower", "ERROR in strict/training if missing or invalid SHA-256"),
        SchemaFieldSpec("license_id", "provenance_rights", "string", False, None, ("non_empty_raw_text",), "strip", "ERROR on null or blank string"),
        SchemaFieldSpec("license_status", "provenance_rights", "string", False, LICENSE_STATUS_VALUES, ("enum_member", "consistent_with_license_id_and_rights"), "strip_upper", "ERROR on unknown enum or contradiction with license_id/booleans"),
        SchemaFieldSpec("attribution_required", "provenance_rights", "bool", False, None, ("strict_bool",), "none", "ERROR on non-bool type or CC attribution mismatch"),
        SchemaFieldSpec("commercial_use_allowed", "provenance_rights", "bool", False, None, ("strict_bool", "false_for_NC_HOLD_UNCLEAR"), "none", "ERROR on non-bool or True under NC/HOLD/RESEARCH_ONLY"),
        SchemaFieldSpec("derivatives_allowed", "provenance_rights", "bool", False, None, ("strict_bool", "false_for_ND_HOLD_UNCLEAR"), "none", "ERROR on non-bool or True under ND/RESEARCH_ONLY"),
        SchemaFieldSpec("redistribution_allowed", "provenance_rights", "bool", False, None, ("strict_bool", "false_for_ND_HOLD_UNCLEAR_UNKNOWN"), "none", "ERROR on non-bool or True under restricted license"),
        # Group E — Eligibility & Audit (4)
        SchemaFieldSpec("is_eligible", "eligibility_audit", "bool", False, None, ("strict_bool", "false_unless_PASS_VALIDATED_ELIGIBLE"), "none", "ERROR on non-bool or True with invalid audio/license/status"),
        SchemaFieldSpec("exclusion_reason", "eligibility_audit", "string", True, None, ("semicolon_codes", "null_when_eligible", "required_when_ineligible"), "none_token_to_null", "ERROR when mismatched with is_eligible or contains blank/unknown code"),
        SchemaFieldSpec("validation_status", "eligibility_audit", "string", False, VALIDATION_STATUS_VALUES, ("enum_member", "VALIDATED_required_when_eligible"), "strip_upper", "ERROR on unknown enum or VALIDATED on failing audio"),
        SchemaFieldSpec("provenance_status", "eligibility_audit", "string", False, PROVENANCE_STATUS_VALUES, ("enum_member", "cannot_be_COMPLETE_with_missing_artist_or_hash"), "strip_upper", "ERROR on unknown enum or COMPLETE with missing artist/hash"),
    ]
    by_name = {spec.name: spec for spec in specs}
    assert tuple(by_name.keys()) == CANONICAL_SCHEMA_V2_COLUMNS
    return by_name


CANONICAL_SCHEMA_V2_FIELDS: dict[str, SchemaFieldSpec] = _build_field_specs()


@dataclass(frozen=True)
class ValidationIssue:
    """Structured diagnostic emitted for a field or cross-field schema violation."""

    record_index: int | None
    track_id: str | None
    field_name: str
    error_code: str
    message: str
    severity: Literal["ERROR", "WARNING", "INFO"] = "ERROR"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class NormalizationRecord:
    """Audit trail entry documenting explicit deterministic value normalization."""

    record_index: int
    track_id: str | None
    field_name: str
    original_value: Any
    normalized_value: Any
    rule: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CanonicalValidationResult:
    """Deterministic validation outcome for Canonical Schema v2 records or tables."""

    valid: bool
    schema_version: str
    task_type: str
    validation_mode: str
    record_count: int
    valid_record_count: int
    invalid_record_count: int
    eligible_record_count: int
    error_count: int
    warning_count: int
    issues: tuple[ValidationIssue, ...]
    normalization_log: tuple[NormalizationRecord, ...]
    missing_columns: tuple[str, ...]
    extra_columns: tuple[str, ...]
    summary_by_error_code: dict[str, int]
    normalized_df: pd.DataFrame | None = field(default=None, repr=False, compare=False)

    def errors(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "ERROR")

    def warnings(self) -> tuple[ValidationIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "WARNING")

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "schema_version": self.schema_version,
            "task_type": self.task_type,
            "validation_mode": self.validation_mode,
            "record_count": self.record_count,
            "valid_record_count": self.valid_record_count,
            "invalid_record_count": self.invalid_record_count,
            "eligible_record_count": self.eligible_record_count,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "issues": [issue.to_dict() for issue in self.issues],
            "normalization_log": [item.to_dict() for item in self.normalization_log],
            "missing_columns": list(self.missing_columns),
            "extra_columns": list(self.extra_columns),
            "summary_by_error_code": dict(self.summary_by_error_code),
        }


@dataclass(frozen=True)
class SchemaCompatibilityReport:
    """Read-only backward compatibility summary for legacy DataFrames without fabrication."""

    detected_schema: str
    compatible_with_v2: bool
    migratable_with_explicit_adapter: bool
    ready_for_v2_training: bool
    is_synthetic: bool
    record_count: int
    present_v2_columns: tuple[str, ...]
    missing_v2_columns: tuple[str, ...]
    missing_by_group: dict[str, list[str]]
    present_legacy_columns: tuple[str, ...]
    unknown_columns: tuple[str, ...]
    legacy_field_mapping_preview: dict[str, dict[str, str]]
    unavailable_provenance_fields: tuple[str, ...]
    fabricated_defaults_used: bool
    non_destructive: bool
    warnings: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "detected_schema": self.detected_schema,
            "compatible_with_v2": self.compatible_with_v2,
            "migratable_with_explicit_adapter": self.migratable_with_explicit_adapter,
            "ready_for_v2_training": self.ready_for_v2_training,
            "is_synthetic": self.is_synthetic,
            "record_count": self.record_count,
            "present_v2_columns": list(self.present_v2_columns),
            "missing_v2_columns": list(self.missing_v2_columns),
            "missing_by_group": {k: list(v) for k, v in self.missing_by_group.items()},
            "present_legacy_columns": list(self.present_legacy_columns),
            "unknown_columns": list(self.unknown_columns),
            "legacy_field_mapping_preview": dict(self.legacy_field_mapping_preview),
            "unavailable_provenance_fields": list(self.unavailable_provenance_fields),
            "fabricated_defaults_used": self.fabricated_defaults_used,
            "non_destructive": self.non_destructive,
            "warnings": list(self.warnings),
        }


def _is_null(value: Any) -> bool:
    if value is None or value is pd.NA:
        return True
    if isinstance(value, (list, tuple, set, dict, np.ndarray)):
        return False
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _strict_bool_value(value: Any) -> bool | None:
    """Return native Python bool ONLY when value is strictly bool or numpy.bool_; reject ints/strs."""
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    return None


def _is_strict_bool(value: Any) -> bool:
    return _strict_bool_value(value) is not None


def _is_strict_int(value: Any) -> bool:
    if isinstance(value, (bool, np.bool_)):
        return False
    return isinstance(value, (int, np.integer))


def _is_strict_real_number(value: Any) -> bool:
    if isinstance(value, (bool, np.bool_, complex, np.complexfloating)):
        return False
    return isinstance(value, (int, float, np.integer, np.floating))


def _contains_synthetic_marker(text: str) -> bool:
    low = text.strip().lower()
    return any(marker in low for marker in SYNTHETIC_MARKERS)


def classify_license_id(license_id: Any) -> str:
    """Classify raw license_id string into explicit missing, unverified, restricted, or verified tiers."""
    if _is_null(license_id) or not isinstance(license_id, str):
        return "MISSING_OR_UNKNOWN"
    low = " ".join(license_id.strip().lower().split())
    if low in MISSING_OR_UNKNOWN_LICENSE_TOKENS:
        return "MISSING_OR_UNKNOWN"
    if any(tok in low for tok in ND_LICENSE_MARKERS) or _ND_WORD_RE.search(low):
        return "EXPLICIT_ND_RESTRICTED"
    if any(tok in low for tok in AMBIGUOUS_OR_RESTRICTED_OTHER_MARKERS):
        return "AMBIGUOUS_OR_OTHER"
    if any(tok in low for tok in UNCLEAR_COPYRIGHT_MARKERS):
        return "UNVERIFIED_RESEARCH_ONLY"
    if any(tok in low for tok in HOLD_CONFLICT_LICENSE_MARKERS):
        return "HOLD_CONFLICT"
    if _UNVERIFIED_CAVEAT_RE.search(low):
        return "UNRECOGNIZED_OR_UNVERIFIED"
    if _CC0_OR_PD_RE.match(low):
        return "VERIFIED_PUBLIC_DOMAIN_OR_CC0"
    if _CC_NC_RE.match(low) or _CC_URL_NC_RE.match(low):
        return "VERIFIED_CC_NC"
    if _CC_PERMISSIVE_RE.match(low) or _CC_URL_PERMISSIVE_RE.match(low):
        return "VERIFIED_CC_PERMISSIVE"
    return "UNRECOGNIZED_OR_UNVERIFIED"


def resolve_taxonomy_vocabulary(
    taxonomy_version: str,
    custom_registry: Mapping[str, Collection[str]] | None = None,
) -> tuple[str, frozenset[str] | None, str | None]:
    """Resolve taxonomy base name, allowed token set, and dataset prefix without merging."""
    if not isinstance(taxonomy_version, str) or not TAXONOMY_VERSION_RE.match(taxonomy_version.strip()):
        return "", None, "Taxonomy version must follow '<taxonomy_name>@<version>' format."
    clean = taxonomy_version.strip()
    base = clean.split("@", 1)[0]

    if custom_registry is not None:
        if clean in custom_registry:
            vocab = custom_registry[clean]
        elif base in custom_registry:
            vocab = custom_registry[base]
        else:
            vocab = BUILTIN_TAXONOMIES.get(base)
    else:
        vocab = BUILTIN_TAXONOMIES.get(base)

    if vocab is None:
        return base, None, f"Unregistered taxonomy vocabulary for taxonomy_version={clean!r}."
    norm_vocab = frozenset(str(tok).strip().lower() for tok in vocab if str(tok).strip())
    if not norm_vocab:
        raise InvalidSchemaDefinitionError(f"Taxonomy {clean!r} defines an empty vocabulary.")
    return base, norm_vocab, None


def _normalize_row(
    row: dict[str, Any],
    idx: int,
    norm_log: list[NormalizationRecord],
) -> dict[str, Any]:
    out = dict(row)
    tid_preview = str(out.get("track_id")) if isinstance(out.get("track_id"), str) else None

    def _record(field_name: str, orig: Any, norm: Any, rule: str) -> None:
        if orig != norm:
            norm_log.append(NormalizationRecord(idx, tid_preview, field_name, orig, norm, rule))
            out[field_name] = norm

    for fld in ("track_id", "dataset_track_id", "label_source", "taxonomy_version", "label_mapping_version", "source_dataset", "dataset_version", "source_record_id", "license_id"):
        val = out.get(fld)
        if isinstance(val, str):
            _record(fld, val, val.strip(), "strip")

    if isinstance(out.get("dataset_id"), str):
        val = out["dataset_id"]
        _record("dataset_id", val, val.strip().lower(), "strip_lower")

    if isinstance(out.get("dataset_track_id"), str):
        val = out["dataset_track_id"]
        _record("dataset_track_id", val, val.strip(), "strip")

    if isinstance(out.get("track_id"), str):
        val = out["track_id"]
        stripped_tid = val.strip()
        if "::" in stripped_tid:
            prefix, rest = stripped_tid.split("::", 1)
            norm_tid = f"{prefix.strip().lower()}::{rest.strip()}"
            _record("track_id", val, norm_tid, "strip_lower_dataset_prefix")
        else:
            _record("track_id", val, stripped_tid, "strip")

    for opt_fld in ("artist_id", "album_id"):
        val = out.get(opt_fld)
        if isinstance(val, str):
            stripped = val.strip()
            _record(opt_fld, val, None if stripped == "" else stripped, "strip_empty_to_none")

    for upper_fld in ("audio_status", "license_status", "validation_status", "provenance_status"):
        val = out.get(upper_fld)
        if isinstance(val, str):
            _record(upper_fld, val, val.strip().upper(), "strip_upper")

    for sha_fld in ("audio_sha256", "metadata_sha256"):
        val = out.get(sha_fld)
        if isinstance(val, str):
            _record(sha_fld, val, val.strip().lower(), "strip_lower")

    if isinstance(out.get("audio_path"), str):
        val = out["audio_path"]
        _record("audio_path", val, val.strip().replace("\\", "/"), "posix_slashes")

    if isinstance(out.get("primary_label"), str):
        val = out["primary_label"]
        stripped = val.strip().lower()
        _record("primary_label", val, None if stripped == "" else stripped, "strip_lower_empty_to_none")

    raw_labels = out.get("labels")
    if isinstance(raw_labels, (list, tuple, np.ndarray)):
        raw_list = list(raw_labels)
        if all(isinstance(item, str) for item in raw_list):
            cleaned = [item.strip().lower() for item in raw_list]
            if cleaned != raw_list or isinstance(raw_labels, (tuple, np.ndarray)):
                _record("labels", raw_list, cleaned, "strip_lower_elements")

    excl = out.get("exclusion_reason")
    if isinstance(excl, str):
        stripped = excl.strip().upper()
        if stripped in {"", "NONE"} and _strict_bool_value(out.get("is_eligible")) is True:
            _record("exclusion_reason", excl, None, "none_token_to_null_for_eligible")
        elif excl != stripped:
            _record("exclusion_reason", excl, stripped, "strip_upper")

    return out


class CanonicalSchemaV2Validator:
    """Deterministic field-level and cross-field validator for Canonical Schema v2."""

    def __init__(
        self,
        *,
        task_type: str,
        validation_mode: str = "strict",
        normalize: bool = False,
        allow_internal_poc: bool = False,
        allow_held_datasets: bool = False,
        require_single_dataset: bool = True,
        taxonomy_registry: Mapping[str, Collection[str]] | None = None,
    ) -> None:
        if task_type not in SUPPORTED_TASK_TYPES:
            raise InvalidTaskTypeError(
                f"Unsupported task_type={task_type!r}. Expected one of {sorted(SUPPORTED_TASK_TYPES)}."
            )
        if validation_mode not in SUPPORTED_VALIDATION_MODES:
            raise InvalidValidationModeError(
                f"Unsupported validation_mode={validation_mode!r}. "
                f"Expected one of {sorted(SUPPORTED_VALIDATION_MODES)}."
            )
        if taxonomy_registry is not None:
            for key, vocab in taxonomy_registry.items():
                if not isinstance(key, str) or not key.strip() or isinstance(vocab, (str, bytes)):
                    raise InvalidSchemaDefinitionError(
                        f"Invalid custom taxonomy entry {key!r}: vocabulary must be a collection of label strings."
                    )
                if not any(isinstance(tok, str) and tok.strip() for tok in vocab):
                    raise InvalidSchemaDefinitionError(
                        f"Custom taxonomy {key!r} must contain at least one non-empty label string."
                    )

        self.task_type = task_type
        self.validation_mode = validation_mode
        self.normalize = normalize
        self.allow_internal_poc = allow_internal_poc
        self.allow_held_datasets = allow_held_datasets
        self.require_single_dataset = require_single_dataset
        self.taxonomy_registry = taxonomy_registry

    def validate_dataframe(self, df: pd.DataFrame) -> CanonicalValidationResult:
        """Validate a Canonical Schema v2 DataFrame without mutating the input."""
        if not isinstance(df, pd.DataFrame):
            raise CanonicalSchemaError(f"Expected pandas.DataFrame, got {type(df).__name__}.")

        col_names = [str(c) for c in df.columns]
        missing_cols = tuple(c for c in CANONICAL_SCHEMA_V2_COLUMNS if c not in col_names)
        extra_cols = tuple(c for c in col_names if c not in CANONICAL_SCHEMA_V2_FIELDS)

        issues: list[ValidationIssue] = []
        norm_log: list[NormalizationRecord] = []

        if len(set(col_names)) != len(col_names):
            dup_cols = sorted({c for c in col_names if col_names.count(c) > 1})
            issues.append(
                ValidationIssue(
                    None, None, "__schema__", "DUPLICATE_COLUMNS",
                    f"DataFrame contains duplicate column names: {dup_cols}.", "ERROR",
                )
            )
        norm_col_groups: dict[str, list[str]] = {}
        for col in col_names:
            norm_col_groups.setdefault(col.strip().lower(), []).append(col)
        ambig_norm_cols = {
            k: v for k, v in norm_col_groups.items() if len(v) > 1 and len(set(v)) > 1
        }
        if ambig_norm_cols:
            issues.append(
                ValidationIssue(
                    None, None, "__schema__", "AMBIGUOUS_DUPLICATE_COLUMNS",
                    f"DataFrame contains case/whitespace-colliding columns: {ambig_norm_cols}.", "ERROR",
                )
            )
        for missing in missing_cols:
            issues.append(
                ValidationIssue(
                    None, None, missing, "MISSING_REQUIRED_COLUMN",
                    f"Canonical Schema v2 requires column {missing!r}.", "ERROR",
                )
            )

        work_rows: list[dict[str, Any]] = []
        seen_track_ids: dict[str, int] = {}
        seen_native_ids: dict[tuple[str, str], int] = {}
        seen_datasets: list[str] = []
        seen_taxonomies: list[str] = []
        invalid_indices: set[int] = set()
        eligible_count = 0

        for pos_idx in range(len(df)):
            raw_row = {col_names[c_idx]: df.iloc[pos_idx, c_idx] for c_idx in range(len(col_names))}
            row = _normalize_row(raw_row, pos_idx, norm_log) if self.normalize else raw_row
            if self.normalize:
                work_rows.append(row)

            row_issues = self._validate_row_dict(
                row,
                pos_idx,
                missing_cols=set(missing_cols),
                extra_cols=extra_cols,
            )
            tid_val = row.get("track_id")
            tid_str = tid_val if isinstance(tid_val, str) and tid_val else None

            if tid_str is not None:
                if tid_str in seen_track_ids:
                    row_issues.append(
                        ValidationIssue(
                            pos_idx, tid_str, "track_id", "DUPLICATE_TRACK_ID",
                            f"Duplicate track_id {tid_str!r} also appears at row {seen_track_ids[tid_str]}.",
                            "ERROR",
                        )
                    )
                else:
                    seen_track_ids[tid_str] = pos_idx

            ds_val = row.get("dataset_id")
            nat_val = row.get("dataset_track_id")
            if isinstance(ds_val, str) and ds_val.strip():
                seen_datasets.append(ds_val.strip().lower())
            tax_val = row.get("taxonomy_version")
            if isinstance(tax_val, str) and tax_val.strip():
                seen_taxonomies.append(tax_val.strip())

            if isinstance(ds_val, str) and ds_val and isinstance(nat_val, str) and nat_val:
                pair = (ds_val, nat_val)
                if pair in seen_native_ids:
                    row_issues.append(
                        ValidationIssue(
                            pos_idx, tid_str, "dataset_track_id", "DUPLICATE_DATASET_TRACK_ID",
                            f"Duplicate (dataset_id, dataset_track_id)={pair!r} also at row {seen_native_ids[pair]}.",
                            "ERROR",
                        )
                    )
                else:
                    seen_native_ids[pair] = pos_idx

            issues.extend(row_issues)
            if any(iss.severity == "ERROR" for iss in row_issues):
                invalid_indices.add(pos_idx)
            elif _strict_bool_value(row.get("is_eligible")) is True and "is_eligible" not in missing_cols:
                eligible_count += 1

        if self.require_single_dataset:
            distinct_ds = sorted(set(seen_datasets))
            if len(distinct_ds) > 1:
                issues.append(
                    ValidationIssue(
                        None, None, "dataset_id", "MIXED_DATASETS_IN_DATAFRAME",
                        f"DataFrame mixes multiple dataset_ids {distinct_ds!r}; isolate each dataset cleanly.", "ERROR",
                    )
                )
            distinct_tax = sorted(set(seen_taxonomies))
            if len(distinct_tax) > 1:
                issues.append(
                    ValidationIssue(
                        None, None, "taxonomy_version", "MIXED_TAXONOMY_VERSIONS_IN_DATAFRAME",
                        f"DataFrame mixes multiple taxonomy_versions {distinct_tax!r}; cross-taxonomy mixing is forbidden.", "ERROR",
                    )
                )

        if missing_cols or any(iss.record_index is None and iss.severity == "ERROR" for iss in issues):
            valid_record_count = 0
            invalid_record_count = len(df)
            eligible_count = 0
        else:
            invalid_record_count = len(invalid_indices)
            valid_record_count = len(df) - invalid_record_count

        error_count = sum(1 for iss in issues if iss.severity == "ERROR")
        warning_count = sum(1 for iss in issues if iss.severity == "WARNING")
        summary_counts: dict[str, int] = {}
        for iss in issues:
            summary_counts[iss.error_code] = summary_counts.get(iss.error_code, 0) + 1

        norm_df_out: pd.DataFrame | None = None
        if self.normalize:
            norm_df_out = pd.DataFrame(work_rows, columns=df.columns) if work_rows else df.copy()

        return CanonicalValidationResult(
            valid=(error_count == 0),
            schema_version=CANONICAL_SCHEMA_VERSION,
            task_type=self.task_type,
            validation_mode=self.validation_mode,
            record_count=len(df),
            valid_record_count=valid_record_count,
            invalid_record_count=invalid_record_count,
            eligible_record_count=eligible_count,
            error_count=error_count,
            warning_count=warning_count,
            issues=tuple(issues),
            normalization_log=tuple(norm_log),
            missing_columns=missing_cols,
            extra_columns=extra_cols,
            summary_by_error_code=dict(sorted(summary_counts.items())),
            normalized_df=norm_df_out,
        )

    def validate_record(self, record: Mapping[str, Any]) -> CanonicalValidationResult:
        """Validate a single Canonical Schema v2 record mapping without DataFrame dtype promotion."""
        if not isinstance(record, Mapping):
            raise CanonicalSchemaError(f"Expected Mapping record, got {type(record).__name__}.")

        col_names = [str(k) for k in record.keys()]
        missing_cols = tuple(c for c in CANONICAL_SCHEMA_V2_COLUMNS if c not in record)
        extra_cols = tuple(c for c in col_names if c not in CANONICAL_SCHEMA_V2_FIELDS)
        issues: list[ValidationIssue] = []
        norm_log: list[NormalizationRecord] = []

        for missing in missing_cols:
            issues.append(
                ValidationIssue(
                    0, record.get("track_id") if isinstance(record.get("track_id"), str) else None,
                    missing, "MISSING_REQUIRED_COLUMN",
                    f"Canonical Schema v2 record is missing required field {missing!r}.", "ERROR",
                )
            )

        raw_row = dict(record)
        row = _normalize_row(raw_row, 0, norm_log) if self.normalize else raw_row
        issues.extend(
            self._validate_row_dict(
                row,
                0,
                missing_cols=set(missing_cols),
                extra_cols=extra_cols,
            )
        )

        error_count = sum(1 for iss in issues if iss.severity == "ERROR")
        warning_count = sum(1 for iss in issues if iss.severity == "WARNING")
        summary_counts: dict[str, int] = {}
        for iss in issues:
            summary_counts[iss.error_code] = summary_counts.get(iss.error_code, 0) + 1

        eligible_count = 1 if (error_count == 0 and _strict_bool_value(row.get("is_eligible")) is True) else 0
        norm_df_out = pd.DataFrame([row]) if self.normalize else None

        return CanonicalValidationResult(
            valid=(error_count == 0),
            schema_version=CANONICAL_SCHEMA_VERSION,
            task_type=self.task_type,
            validation_mode=self.validation_mode,
            record_count=1,
            valid_record_count=1 if error_count == 0 else 0,
            invalid_record_count=0 if error_count == 0 else 1,
            eligible_record_count=eligible_count,
            error_count=error_count,
            warning_count=warning_count,
            issues=tuple(issues),
            normalization_log=tuple(norm_log),
            missing_columns=missing_cols,
            extra_columns=extra_cols,
            summary_by_error_code=dict(sorted(summary_counts.items())),
            normalized_df=norm_df_out,
        )

    def _validate_row_dict(
        self,
        row: dict[str, Any],
        idx: int,
        *,
        missing_cols: set[str],
        extra_cols: tuple[str, ...],
    ) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        raw_tid = row.get("track_id")
        tid = raw_tid if isinstance(raw_tid, str) and raw_tid.strip() else None

        def add_issue(
            field_name: str,
            code: str,
            message: str,
            severity: Literal["ERROR", "WARNING", "INFO"] = "ERROR",
        ) -> None:
            issues.append(ValidationIssue(idx, tid, field_name, code, message, severity))

        # Guard against synthetic data masquerading as real Canonical Schema v2 data.
        self._check_synthetic_contamination(row, extra_cols, add_issue)

        # Group A — Identity
        self._check_identity_group(row, missing_cols, add_issue)

        # Group B — Audio
        self._check_audio_group(row, missing_cols, add_issue)

        # Group C — Labels
        self._check_labels_group(row, missing_cols, add_issue)

        # Group D — Provenance & Rights
        self._check_provenance_rights_group(row, missing_cols, add_issue)

        # Group E — Eligibility & Audit + Cross-Group Invariants
        self._check_eligibility_and_cross_invariants(row, missing_cols, add_issue)

        return issues

    def _check_synthetic_contamination(
        self,
        row: dict[str, Any],
        extra_cols: tuple[str, ...],
        add_issue: Any,
    ) -> None:
        norm_key_lookup: dict[str, str] = {}
        for col in extra_cols:
            norm_key_lookup.setdefault(str(col).strip().lower(), str(col))

        synth_col = norm_key_lookup.get("is_synthetic")
        if synth_col is not None:
            synth_raw = row.get(synth_col)
            synth_bool = _strict_bool_value(synth_raw)
            if synth_bool is True:
                add_issue(
                    "is_synthetic", "SYNTHETIC_RECORD_REJECTED_AS_REAL",
                    f"Column {synth_col!r} carries is_synthetic=True and must not enter real Canonical Schema v2 data.",
                )
                return
            if not _is_null(synth_raw) and synth_bool is None:
                add_issue(
                    "is_synthetic", "INVALID_DATA_TYPE",
                    f"{synth_col} must be strict bool when supplied, got {type(synth_raw).__name__} ({synth_raw!r}).",
                )
        origin_col = norm_key_lookup.get("data_origin")
        if origin_col is not None and isinstance(row.get(origin_col), str) and _contains_synthetic_marker(row[origin_col]):
            add_issue(
                "data_origin", "SYNTHETIC_RECORD_REJECTED_AS_REAL",
                f"Record origin {row[origin_col]!r} in column {origin_col!r} marks synthetic data; cannot validate as real.",
            )
            return
        for fld in ("track_id", "dataset_track_id", "source_dataset", "label_source"):
            val = row.get(fld)
            if isinstance(val, str) and _contains_synthetic_marker(val):
                add_issue(
                    fld, "SYNTHETIC_RECORD_REJECTED_AS_REAL",
                    f"Field {fld}={val!r} contains synthetic marker; synthetic data cannot masquerade as real.",
                )

    def _check_identity_group(self, row: dict[str, Any], missing_cols: set[str], add_issue: Any) -> None:
        ds = row.get("dataset_id")
        tid = row.get("track_id")
        dtid = row.get("dataset_track_id")
        artist = row.get("artist_id")
        album = row.get("album_id")

        if "dataset_id" not in missing_cols:
            if _is_null(ds) or not isinstance(ds, str):
                add_issue("dataset_id", "INVALID_DATA_TYPE" if not _is_null(ds) else "MISSING_REQUIRED_FIELD", "dataset_id must be a non-null string.")
            elif ds == "synthetic" or ds not in SUPPORTED_DATASET_IDS:
                code = "SYNTHETIC_RECORD_REJECTED_AS_REAL" if ds == "synthetic" else "INVALID_DATASET_ID"
                add_issue("dataset_id", code, f"Unsupported dataset_id={ds!r}; expected one of {sorted(SUPPORTED_DATASET_IDS)}.")
            elif DATASET_TASK_TYPES.get(ds) != self.task_type and self.validation_mode != "catalog_audit":
                add_issue(
                    "dataset_id", "TASK_DATASET_MISMATCH",
                    f"Dataset {ds!r} native task_type is {DATASET_TASK_TYPES[ds]!r}, not {self.task_type!r}.",
                )

        if "dataset_track_id" not in missing_cols:
            if _is_null(dtid):
                add_issue("dataset_track_id", "MISSING_REQUIRED_FIELD", "dataset_track_id cannot be null.")
            elif not isinstance(dtid, str):
                add_issue("dataset_track_id", "INVALID_DATA_TYPE", f"dataset_track_id must be str, got {type(dtid).__name__}.")
            elif not dtid.strip():
                add_issue("dataset_track_id", "EMPTY_REQUIRED_FIELD", "dataset_track_id cannot be blank.")

        if "track_id" not in missing_cols:
            if _is_null(tid):
                add_issue("track_id", "MISSING_REQUIRED_FIELD", "track_id cannot be null.")
            elif not isinstance(tid, str):
                add_issue("track_id", "INVALID_DATA_TYPE", f"track_id must be str, got {type(tid).__name__}.")
            elif not tid.strip():
                add_issue("track_id", "EMPTY_REQUIRED_FIELD", "track_id cannot be blank.")
            elif "::" not in tid:
                add_issue("track_id", "INVALID_TRACK_ID_FORMAT", f"track_id {tid!r} must use '<dataset_id>::<dataset_track_id>' format.")
            elif isinstance(ds, str) and isinstance(dtid, str) and tid != f"{ds}::{dtid}":
                add_issue("track_id", "TRACK_ID_COMPONENT_MISMATCH", f"track_id {tid!r} does not equal '{ds}::{dtid}'.")

        if "artist_id" not in missing_cols and not _is_null(artist):
            if not isinstance(artist, str):
                add_issue("artist_id", "INVALID_DATA_TYPE", f"artist_id must be str or null, got {type(artist).__name__}.")
            elif not artist.strip():
                add_issue("artist_id", "EMPTY_STRING_ARTIST_ID", "Missing artist_id must be None/NA, never empty string ''.")
            elif artist.strip().lower() in FAKE_IDENTITY_TOKENS:
                add_issue("artist_id", "FABRICATED_ARTIST_ID", f"Placeholder artist_id={artist!r} is forbidden; use None when absent.")

        if "album_id" not in missing_cols and not _is_null(album):
            if not isinstance(album, str):
                add_issue("album_id", "INVALID_DATA_TYPE", f"album_id must be str or null, got {type(album).__name__}.")
            elif not album.strip():
                add_issue("album_id", "EMPTY_STRING_ALBUM_ID", "Missing album_id must be None/NA, never empty string ''.")

    def _check_audio_group(
        self,
        row: dict[str, Any],
        missing_cols: set[str],
        add_issue: Any,
    ) -> None:
        audio_path = row.get("audio_path")
        audio_sha = row.get("audio_sha256")
        size_bytes = row.get("audio_size_bytes")
        duration = row.get("duration_seconds")
        sr = row.get("sample_rate")
        channels = row.get("channels")
        status = row.get("audio_status")

        if "audio_status" not in missing_cols:
            if _is_null(status):
                add_issue("audio_status", "MISSING_REQUIRED_FIELD", "audio_status cannot be null.")
            elif not isinstance(status, str):
                add_issue("audio_status", "INVALID_DATA_TYPE", f"audio_status must be str, got {type(status).__name__}.")
            elif status not in AUDIO_STATUS_VALUES:
                add_issue("audio_status", "INVALID_AUDIO_STATUS", f"Unknown audio_status={status!r}.")

        if "audio_path" not in missing_cols and not _is_null(audio_path):
            if not isinstance(audio_path, str):
                add_issue("audio_path", "INVALID_DATA_TYPE", f"audio_path must be str or null, got {type(audio_path).__name__}.")
            elif not audio_path.strip():
                add_issue("audio_path", "EMPTY_AUDIO_PATH", "audio_path cannot be blank string when non-null.")
            else:
                norm_p = audio_path.replace("\\", "/")
                parts = PurePosixPath(norm_p).parts
                base_name = PurePosixPath(norm_p).name
                if ".." in parts:
                    add_issue("audio_path", "PATH_TRAVERSAL_NOT_ALLOWED", f"audio_path {audio_path!r} escapes dataset root ('..').")
                if base_name.startswith("._"):
                    add_issue("audio_path", "MACOS_SIDECAR_FORBIDDEN", f"AppleDouble sidecar {audio_path!r} must be rejected prior to v2 emission.")

        if "audio_sha256" not in missing_cols and not _is_null(audio_sha):
            if not isinstance(audio_sha, str):
                add_issue("audio_sha256", "INVALID_DATA_TYPE", f"audio_sha256 must be str or null, got {type(audio_sha).__name__}.")
            elif not SHA256_LOWER_RE.match(audio_sha):
                add_issue("audio_sha256", "INVALID_SHA256_FORMAT", f"audio_sha256 {audio_sha!r} must be a 64-character lowercase hex SHA-256 digest.")

        if "audio_size_bytes" not in missing_cols and not _is_null(size_bytes):
            if not _is_strict_int(size_bytes):
                add_issue("audio_size_bytes", "INVALID_DATA_TYPE", f"audio_size_bytes must be non-bool integer, got {type(size_bytes).__name__} ({size_bytes!r}).")
            elif int(size_bytes) < 0:
                add_issue("audio_size_bytes", "NEGATIVE_AUDIO_SIZE", f"audio_size_bytes must be >= 0, got {size_bytes}.")
            elif int(size_bytes) == 0 and status == "PASS":
                add_issue("audio_size_bytes", "ZERO_BYTE_PASS_AUDIO", "Zero-byte file cannot report audio_status='PASS'.")

        if "duration_seconds" not in missing_cols and not _is_null(duration):
            if not _is_strict_real_number(duration):
                add_issue("duration_seconds", "INVALID_DATA_TYPE", f"duration_seconds must be float/int, got {type(duration).__name__} ({duration!r}).")
            else:
                dur_f = float(duration)
                if not math.isfinite(dur_f):
                    add_issue("duration_seconds", "NON_FINITE_DURATION", f"duration_seconds must be finite, got {duration!r}.")
                elif dur_f <= 0.0:
                    add_issue("duration_seconds", "INVALID_AUDIO_DURATION", f"duration_seconds must be > 0.0, got {dur_f}.")

        if "sample_rate" not in missing_cols and not _is_null(sr):
            if not _is_strict_int(sr):
                add_issue("sample_rate", "INVALID_DATA_TYPE", f"sample_rate must be non-bool integer Hz, got {type(sr).__name__} ({sr!r}).")
            elif int(sr) < MIN_SAMPLE_RATE_HZ or int(sr) > MAX_SAMPLE_RATE_HZ:
                add_issue(
                    "sample_rate", "INVALID_SAMPLE_RATE",
                    f"sample_rate {sr} Hz out of supported PCM range [{MIN_SAMPLE_RATE_HZ}, {MAX_SAMPLE_RATE_HZ}].",
                )

        if "channels" not in missing_cols and not _is_null(channels):
            if not _is_strict_int(channels):
                add_issue("channels", "INVALID_DATA_TYPE", f"channels must be non-bool integer, got {type(channels).__name__} ({channels!r}).")
            elif int(channels) < 1 or int(channels) > MAX_AUDIO_CHANNELS:
                add_issue("channels", "INVALID_CHANNELS", f"channels {channels} out of range [1, {MAX_AUDIO_CHANNELS}].")

        if status == "PASS":
            for req_pass_fld in ("audio_path", "audio_sha256", "audio_size_bytes", "duration_seconds", "sample_rate", "channels"):
                if req_pass_fld not in missing_cols and _is_null(row.get(req_pass_fld)):
                    add_issue(req_pass_fld, "MISSING_AUDIO_METADATA_FOR_PASS", f"{req_pass_fld} is required when audio_status='PASS'.")
        elif status == "MISSING" and "audio_path" not in missing_cols and not _is_null(audio_path):
            # Missing local audio path may only hold path if explicitly unverified/missing on disk; warn on ambiguity.
            pass

    def _check_labels_group(self, row: dict[str, Any], missing_cols: set[str], add_issue: Any) -> None:
        primary = row.get("primary_label")
        labels = row.get("labels")
        label_source = row.get("label_source")
        tax_ver = row.get("taxonomy_version")
        map_ver = row.get("label_mapping_version")
        ds = row.get("dataset_id")
        is_eligible = row.get("is_eligible")
        excl = row.get("exclusion_reason") or ""
        val_status = row.get("validation_status")

        if "label_source" not in missing_cols:
            if _is_null(label_source) or not isinstance(label_source, str) or not label_source.strip():
                add_issue("label_source", "MISSING_REQUIRED_FIELD" if _is_null(label_source) else "INVALID_LABEL_SOURCE", "label_source must be a non-empty string.")

        if "label_mapping_version" not in missing_cols:
            if _is_null(map_ver) or not isinstance(map_ver, str):
                add_issue("label_mapping_version", "MISSING_REQUIRED_FIELD" if _is_null(map_ver) else "INVALID_DATA_TYPE", "label_mapping_version must be a string.")
            elif not MAPPING_VERSION_RE.match(map_ver):
                add_issue("label_mapping_version", "INVALID_MAPPING_VERSION", f"label_mapping_version {map_ver!r} must follow '<name>@<version>'.")

        vocab: frozenset[str] | None = None
        if "taxonomy_version" not in missing_cols:
            if _is_null(tax_ver) or not isinstance(tax_ver, str):
                add_issue("taxonomy_version", "MISSING_REQUIRED_FIELD" if _is_null(tax_ver) else "INVALID_DATA_TYPE", "taxonomy_version must be a string.")
            else:
                tax_base, resolved_vocab, tax_err = resolve_taxonomy_vocabulary(tax_ver, self.taxonomy_registry)
                if tax_err is not None:
                    add_issue("taxonomy_version", "UNREGISTERED_TAXONOMY_VERSION" if tax_base else "INVALID_TAXONOMY_VERSION", tax_err)
                else:
                    vocab = resolved_vocab
                    if isinstance(ds, str) and ds in SUPPORTED_DATASET_IDS and not tax_base.startswith(ds):
                        add_issue(
                            "taxonomy_version", "TAXONOMY_DATASET_MISMATCH",
                            f"Taxonomy {tax_ver!r} does not belong to dataset_id={ds!r}.",
                        )

        # Validate labels collection structure & element types independently from task semantics.
        parsed_labels: list[str] | None = None
        if "labels" not in missing_cols:
            if _is_null(labels) or isinstance(labels, (str, bytes, dict, set)) or not isinstance(labels, (list, tuple, np.ndarray)):
                add_issue(
                    "labels", "MALFORMED_LABEL_COLLECTION",
                    f"labels must be an ordered list/tuple of strings (never str/None/dict/scalar), got {type(labels).__name__}.",
                )
            else:
                items = list(labels)
                bad_elems = [item for item in items if not isinstance(item, str) or not item.strip()]
                if bad_elems:
                    add_issue(
                        "labels", "MALFORMED_LABEL_COLLECTION",
                        f"Every element in labels must be a non-empty string; invalid elements: {bad_elems[:5]!r}.",
                    )
                else:
                    if not self.normalize and any(item != item.strip().lower() for item in items):
                        add_issue(
                            "labels", "UNNORMALIZED_LABEL_TOKEN",
                            "Label tokens must be stripped lowercase (pass normalize=True to normalize explicitly).",
                        )
                    norm_items = [item.strip().lower() for item in items]
                    if len(set(norm_items)) != len(norm_items):
                        add_issue(
                            "labels", "DUPLICATE_MULTI_LABELS",
                            f"labels contains duplicate entries after normalization: {items!r}.",
                        )
                    if vocab is not None:
                        unknown = [tok for tok in norm_items if tok not in vocab]
                        if unknown:
                            add_issue(
                                "labels", "UNKNOWN_TAXONOMY_LABEL",
                                f"Labels {unknown!r} are not members of taxonomy {tax_ver!r}.",
                            )
                    parsed_labels = norm_items

        # Validate task-specific label semantics (Single-label vs Multi-label completely independent).
        if self.task_type == "single_label":
            norm_p: str | None = None
            if "primary_label" not in missing_cols:
                if _is_null(primary):
                    add_issue("primary_label", "MISSING_PRIMARY_LABEL", "Single-label task requires non-null primary_label.")
                elif not isinstance(primary, str):
                    add_issue("primary_label", "INVALID_DATA_TYPE", f"primary_label must be str, got {type(primary).__name__}.")
                elif not primary.strip():
                    add_issue("primary_label", "MISSING_PRIMARY_LABEL", "primary_label cannot be blank in single_label mode.")
                elif COMPOUND_LABEL_DELIM_RE.search(primary):
                    add_issue(
                        "primary_label", "MULTIPLE_PRIMARY_LABELS",
                        f"primary_label {primary!r} contains multi-label delimiters; never coerce multi-label values into single_label.",
                    )
                else:
                    norm_p = primary.strip().lower()
                    if not self.normalize and primary != norm_p:
                        add_issue("primary_label", "UNNORMALIZED_LABEL_TOKEN", f"primary_label {primary!r} must be stripped lowercase.")
                    if vocab is not None and norm_p not in vocab:
                        add_issue("primary_label", "UNKNOWN_TAXONOMY_LABEL", f"primary_label {norm_p!r} is outside taxonomy {tax_ver!r}.")

            if parsed_labels is not None:
                if len(parsed_labels) == 0:
                    add_issue("labels", "MISSING_LABELS_IN_SINGLE_LABEL", "Single-label record must carry exactly 1 label inside labels.")
                elif len(parsed_labels) > 1:
                    add_issue(
                        "labels", "MULTIPLE_LABELS_IN_SINGLE_LABEL",
                        f"Single-label record cannot contain {len(parsed_labels)} labels ({parsed_labels!r}); never silently pick one.",
                    )
                elif norm_p is not None and parsed_labels[0] != norm_p:
                    add_issue(
                        "labels", "PRIMARY_LABELS_MISMATCH",
                        f"Single-label mismatch: primary_label={norm_p!r} vs labels={parsed_labels!r}.",
                    )
        else:  # multi_label
            if parsed_labels is not None and len(parsed_labels) == 0:
                is_elig_b = _strict_bool_value(is_eligible)
                audit_empty_ok = (
                    self.validation_mode == "catalog_audit"
                    and is_elig_b is False
                    and val_status == "INVALID_LABELS"
                    and "EMPTY_LABELS" in str(excl)
                )
                add_issue(
                    "labels", "EMPTY_LABEL_COLLECTION",
                    "Multi-label record has empty labels=[]; unlabeled records must stay excluded from training.",
                    "WARNING" if audit_empty_ok else "ERROR",
                )
            if "primary_label" not in missing_cols and not _is_null(primary):
                if not isinstance(primary, str):
                    add_issue("primary_label", "INVALID_DATA_TYPE", f"primary_label must be str or None, got {type(primary).__name__}.")
                elif COMPOUND_LABEL_DELIM_RE.search(primary):
                    add_issue("primary_label", "MULTIPLE_PRIMARY_LABELS", f"primary_label {primary!r} cannot contain compound delimiters.")
                elif parsed_labels is not None:
                    norm_p = primary.strip().lower()
                    if len(parsed_labels) == 0:
                        add_issue("primary_label", "PRIMARY_LABELS_MISMATCH", "primary_label must be None when labels is empty [].")
                    elif norm_p not in parsed_labels:
                        add_issue("primary_label", "PRIMARY_LABELS_MISMATCH", f"primary_label={norm_p!r} is not present in labels={parsed_labels!r}.")

    def _check_provenance_rights_group(self, row: dict[str, Any], missing_cols: set[str], add_issue: Any) -> None:
        ds = row.get("dataset_id")
        ds_ver = row.get("dataset_version")
        meta_sha = row.get("metadata_sha256")
        lic_id = row.get("license_id")
        lic_status = row.get("license_status")
        attr = row.get("attribution_required")
        comm = row.get("commercial_use_allowed")
        deriv = row.get("derivatives_allowed")
        redist = row.get("redistribution_allowed")
        prov_status = row.get("provenance_status")
        is_eligible = row.get("is_eligible")

        for req_str in ("source_dataset", "source_record_id", "license_id"):
            if req_str not in missing_cols:
                val = row.get(req_str)
                if _is_null(val) or not isinstance(val, str) or not val.strip():
                    add_issue(req_str, "MISSING_REQUIRED_FIELD" if _is_null(val) else "EMPTY_REQUIRED_FIELD", f"{req_str} cannot be null or empty.")

        if "dataset_version" not in missing_cols:
            if _is_null(ds_ver) or not isinstance(ds_ver, str):
                add_issue("dataset_version", "MISSING_REQUIRED_FIELD" if _is_null(ds_ver) else "INVALID_DATA_TYPE", "dataset_version must be a string.")
            else:
                low_ver = ds_ver.strip().lower()
                if low_ver in PLACEHOLDER_VERSIONS:
                    add_issue("dataset_version", "UNVERIFIED_DATASET_VERSION", f"dataset_version={ds_ver!r} is a placeholder, not an immutable release/checksum.")
                elif isinstance(ds, str) and ds != "mtg_jamendo" and (low_ver == MTG_OFFICIAL_COMMIT_SHA or low_ver.startswith(MTG_SHORT_COMMIT_SHA)):
                    add_issue(
                        "dataset_version", "MTG_VERSION_CONTAMINATION",
                        f"Non-MTG dataset {ds!r} must not inherit MTG commit SHA {ds_ver!r}.",
                    )

        if "metadata_sha256" not in missing_cols:
            is_elig_b = _strict_bool_value(is_eligible)
            allow_audit_unavailable = (
                self.validation_mode == "catalog_audit"
                and prov_status == "HOLD_UNVERIFIED"
                and is_elig_b is False
                and _is_null(meta_sha)
            )
            if allow_audit_unavailable:
                add_issue("metadata_sha256", "UNAVAILABLE_PROVENANCE", "Historical metadata_sha256 is unavailable (preserved as None under HOLD_UNVERIFIED audit).", "WARNING")
            elif _is_null(meta_sha):
                add_issue("metadata_sha256", "MISSING_PROVENANCE_DIGEST", "metadata_sha256 is missing; provenance cannot be verified or fabricated.")
            elif not isinstance(meta_sha, str) or not SHA256_LOWER_RE.match(meta_sha):
                add_issue("metadata_sha256", "INVALID_SHA256_FORMAT", f"metadata_sha256 {meta_sha!r} must be a 64-character lowercase hex digest.")

        for bool_fld in ("attribution_required", "commercial_use_allowed", "derivatives_allowed", "redistribution_allowed"):
            if bool_fld not in missing_cols:
                val = row.get(bool_fld)
                if not _is_strict_bool(val):
                    add_issue(bool_fld, "INVALID_DATA_TYPE", f"{bool_fld} must be strict bool, got {type(val).__name__} ({val!r}).")

        if "license_status" not in missing_cols:
            if _is_null(lic_status) or not isinstance(lic_status, str):
                add_issue("license_status", "MISSING_REQUIRED_FIELD" if _is_null(lic_status) else "INVALID_DATA_TYPE", "license_status must be a string.")
            elif lic_status not in LICENSE_STATUS_VALUES:
                add_issue("license_status", "INVALID_LICENSE_STATUS", f"Unknown license_status={lic_status!r}; never infer license from dataset name.")
            else:
                self._check_license_consistency(lic_id, lic_status, attr, comm, deriv, redist, add_issue)

    @staticmethod
    def _check_license_consistency(
        lic_id: Any,
        lic_status: str,
        attr: Any,
        comm: Any,
        deriv: Any,
        redist: Any,
        add_issue: Any,
    ) -> None:
        attr_b = _strict_bool_value(attr)
        comm_b = _strict_bool_value(comm)
        deriv_b = _strict_bool_value(deriv)
        redist_b = _strict_bool_value(redist)
        lic_cat = classify_license_id(lic_id)

        if lic_status == "ELIGIBLE_PERMISSIVE":
            if comm_b is False:
                add_issue("commercial_use_allowed", "LICENSE_RIGHTS_CONFLICT", "ELIGIBLE_PERMISSIVE requires commercial_use_allowed=True (use ELIGIBLE_NC_SA for non-commercial tracks).")
            if deriv_b is False:
                add_issue("derivatives_allowed", "LICENSE_RIGHTS_CONFLICT", "ELIGIBLE_PERMISSIVE requires derivatives_allowed=True (use EXCLUDED_ND when derivatives are forbidden).")
        if lic_status == "ELIGIBLE_NC_SA" and comm_b is True:
            add_issue("commercial_use_allowed", "LICENSE_RIGHTS_CONFLICT", "ELIGIBLE_NC_SA cannot allow commercial use.")
        if lic_status == "ELIGIBLE_NC_SA" and redist_b is True:
            add_issue("redistribution_allowed", "LICENSE_RIGHTS_CONFLICT", "ELIGIBLE_NC_SA does not clear unrestricted redistribution_allowed=True without separate rights clearance.")
        if lic_status == "EXCLUDED_ND" and deriv_b is True:
            add_issue("derivatives_allowed", "LICENSE_RIGHTS_CONFLICT", "EXCLUDED_ND cannot set derivatives_allowed=True.")
        if lic_status == "EXCLUDED_ND" and redist_b is True:
            add_issue("redistribution_allowed", "LICENSE_RIGHTS_CONFLICT", "EXCLUDED_ND cannot set redistribution_allowed=True.")
        if lic_status == "EXCLUDED_UNKNOWN_OR_OTHER" and any(flag is True for flag in (comm_b, deriv_b, redist_b)):
            add_issue("license_status", "LICENSE_RIGHTS_CONFLICT", "EXCLUDED_UNKNOWN_OR_OTHER cannot grant commercial/derivative/redistribution permissions.")
        if lic_status in {"RESEARCH_ONLY_UNCLEAR_COPYRIGHT", "RIGHTS_CONFLICT_HOLD"}:
            if comm_b is True or deriv_b is True or redist_b is True:
                add_issue("license_status", "LICENSE_RIGHTS_CONFLICT", f"{lic_status} prohibits commercial, derivative, and redistribution flags.")

        # Enforce strict verified-license allowlist for all ELIGIBLE_* statuses (fail closed on missing/unverified/ambiguous).
        if lic_status in TRAINING_ELIGIBLE_LICENSE_STATUSES:
            if lic_cat == "MISSING_OR_UNKNOWN":
                add_issue(
                    "license_status", "MISSING_OR_UNKNOWN_LICENSE_CANNOT_BE_ELIGIBLE",
                    f"Missing/unknown license_id {lic_id!r} cannot be mapped to {lic_status!r}.",
                )
            elif lic_cat == "EXPLICIT_ND_RESTRICTED":
                add_issue(
                    "license_status", "LICENSE_STATUS_TEXT_CONFLICT",
                    f"NoDerivatives license_id {lic_id!r} cannot map to {lic_status!r}.",
                )
            elif lic_cat in {"AMBIGUOUS_OR_OTHER", "UNVERIFIED_RESEARCH_ONLY", "HOLD_CONFLICT", "UNRECOGNIZED_OR_UNVERIFIED"}:
                add_issue(
                    "license_status", "UNVERIFIED_OR_RESTRICTED_LICENSE_STATUS",
                    f"Unverified or restricted license_id {lic_id!r} ({lic_cat}) cannot be granted {lic_status!r} without explicit verified mapping.",
                )
            elif lic_cat == "VERIFIED_CC_NC" and lic_status == "ELIGIBLE_PERMISSIVE":
                add_issue(
                    "license_status", "LICENSE_STATUS_TEXT_CONFLICT",
                    f"NonCommercial license_id {lic_id!r} cannot be classified as ELIGIBLE_PERMISSIVE.",
                )

        if lic_cat == "EXPLICIT_ND_RESTRICTED" and (deriv_b is True or redist_b is True):
            add_issue("license_status", "LICENSE_RIGHTS_CONFLICT", f"NoDerivatives license_id {lic_id!r} forbids derivatives/redistribution.")
        if lic_cat == "VERIFIED_CC_NC" and comm_b is True:
            add_issue("commercial_use_allowed", "LICENSE_STATUS_TEXT_CONFLICT", f"NonCommercial license_id {lic_id!r} contradicts commercial_use_allowed=True.")
        if lic_cat in {"VERIFIED_CC_PERMISSIVE", "VERIFIED_CC_NC"} and attr_b is False:
            add_issue("attribution_required", "LICENSE_ATTRIBUTION_CONFLICT", f"CC Attribution license {lic_id!r} requires attribution_required=True.")

    def _check_eligibility_and_cross_invariants(self, row: dict[str, Any], missing_cols: set[str], add_issue: Any) -> None:
        is_eligible_raw = row.get("is_eligible")
        elig_b = _strict_bool_value(is_eligible_raw)
        excl = row.get("exclusion_reason")
        val_status = row.get("validation_status")
        prov_status = row.get("provenance_status")
        audio_status = row.get("audio_status")
        lic_status = row.get("license_status")
        artist = row.get("artist_id")
        audio_sha = row.get("audio_sha256")
        meta_sha = row.get("metadata_sha256")
        ds = row.get("dataset_id")

        if "is_eligible" not in missing_cols and elig_b is None:
            add_issue("is_eligible", "INVALID_DATA_TYPE", f"is_eligible must be strict bool, got {type(is_eligible_raw).__name__}.")
        if "validation_status" not in missing_cols:
            if _is_null(val_status) or not isinstance(val_status, str) or val_status not in VALIDATION_STATUS_VALUES:
                add_issue("validation_status", "INVALID_VALIDATION_STATUS", f"Unknown validation_status={val_status!r}.")
        if "provenance_status" not in missing_cols:
            if _is_null(prov_status) or not isinstance(prov_status, str) or prov_status not in PROVENANCE_STATUS_VALUES:
                add_issue("provenance_status", "INVALID_PROVENANCE_STATUS", f"Unknown provenance_status={prov_status!r}.")

        # Exclusion reason consistency vs is_eligible
        if "is_eligible" not in missing_cols and "exclusion_reason" not in missing_cols:
            if not _is_null(excl) and not isinstance(excl, str):
                add_issue("exclusion_reason", "INVALID_DATA_TYPE", f"exclusion_reason must be str or null, got {type(excl).__name__}.")
            elif elig_b is True:
                if not _is_null(excl):
                    cleaned = excl.strip().upper()
                    if cleaned == "NONE" and not self.normalize:
                        add_issue("exclusion_reason", "ELIGIBLE_WITH_EXCLUSION_REASON", "Eligible record should set exclusion_reason=None (pass normalize=True or use None).")
                    elif cleaned not in {"NONE", ""}:
                        add_issue("exclusion_reason", "ELIGIBLE_WITH_EXCLUSION_REASON", f"Eligible record cannot carry exclusion_reason={excl!r}.")
            elif elig_b is False:
                if _is_null(excl) or not str(excl).strip() or str(excl).strip().upper() in {"NONE", "N/A", "NA"}:
                    add_issue("exclusion_reason", "INELIGIBLE_WITHOUT_EXCLUSION_REASON", "Ineligible record (is_eligible=False) must record non-empty exclusion_reason codes.")
                else:
                    tokens = [t.strip() for t in str(excl).split(";")]
                    if any(t == "" for t in tokens):
                        add_issue("exclusion_reason", "MALFORMED_EXCLUSION_REASON", f"Blank segment in semicolon-joined exclusion_reason={excl!r}.")
                    unknown_codes = [t for t in tokens if t and t not in KNOWN_EXCLUSION_REASONS]
                    if unknown_codes:
                        add_issue("exclusion_reason", "UNKNOWN_EXCLUSION_REASON_CODE", f"Unrecognized exclusion reason code(s): {unknown_codes!r}.")

        # Cross-checks preventing unverified/invalid data from slipping into eligible/COMPLETE state
        if elig_b is True:
            ds_norm = ds.strip().lower() if isinstance(ds, str) else ""
            if ds_norm in HOLD_DATASETS and not self.allow_held_datasets:
                add_issue(
                    "dataset_id", "DATASET_ON_HOLD_CANNOT_BE_ELIGIBLE",
                    f"Dataset {ds!r} is currently on governance HOLD and cannot be marked is_eligible=True without explicit hold override.",
                )
            if audio_status != "PASS":
                add_issue("is_eligible", "ELIGIBLE_WITHOUT_PASS_AUDIO", f"is_eligible=True requires audio_status='PASS' (got {audio_status!r}).")
            if val_status != "VALIDATED":
                add_issue("is_eligible", "INELIGIBLE_VALIDATION_STATUS_CONFLICT", f"is_eligible=True requires validation_status='VALIDATED' (got {val_status!r}).")
            if lic_status in NON_ELIGIBLE_LICENSE_STATUSES:
                add_issue("is_eligible", "INELIGIBLE_LICENSE_CONFLICT", f"License status {lic_status!r} cannot be marked is_eligible=True.")
            if prov_status == "HOLD_UNVERIFIED":
                add_issue("is_eligible", "ELIGIBLE_WITH_UNVERIFIED_PROVENANCE", "is_eligible=True is incompatible with provenance_status='HOLD_UNVERIFIED'.")
            if lic_status == "RESEARCH_ONLY_UNCLEAR_COPYRIGHT":
                if ds_norm not in INTERNAL_POC_ELIGIBLE_DATASETS:
                    add_issue(
                        "license_status", "UNCLEAR_COPYRIGHT_DATASET_NOT_POC_APPROVED",
                        f"RESEARCH_ONLY_UNCLEAR_COPYRIGHT cannot be eligible on {ds!r}; only approved internal POC dataset(s) {sorted(INTERNAL_POC_ELIGIBLE_DATASETS)} may opt in.",
                    )
                elif not self.allow_internal_poc:
                    add_issue(
                        "license_status", "LICENSE_POC_ONLY_NOT_PRODUCTION_ELIGIBLE",
                        "RESEARCH_ONLY_UNCLEAR_COPYRIGHT requires explicit allow_internal_poc=True on approved POC datasets and is never generally training/production eligible.",
                    )

        if self.validation_mode == "training" and elig_b is not True:
            add_issue("is_eligible", "NOT_ELIGIBLE_FOR_TRAINING", "Training mode requires is_eligible=True on every record.")

        if isinstance(audio_status, str) and audio_status != "PASS" and val_status == "VALIDATED":
            code = "AUDIO_VALIDATION_STATUS_MISMATCH" if audio_status.startswith("FAIL_") else "UNVERIFIED_AUDIO_CLAIMED_VALIDATED"
            add_issue("validation_status", code, f"validation_status cannot be 'VALIDATED' when audio_status={audio_status!r}.")

        # Provenance honesty checks (missing artist_id / missing audio hash / missing metadata hash)
        if prov_status == "COMPLETE":
            if _is_null(artist):
                add_issue("provenance_status", "PROVENANCE_ARTIST_STATUS_MISMATCH", "provenance_status='COMPLETE' forbidden when artist_id is null (use PARTIAL_MISSING_ARTIST_ID).")
            if _is_null(audio_sha):
                add_issue("provenance_status", "PROVENANCE_AUDIO_HASH_STATUS_MISMATCH", "provenance_status='COMPLETE' forbidden when audio_sha256 is null.")
            if _is_null(meta_sha):
                add_issue("provenance_status", "UNVERIFIED_PROVENANCE_CLAIMED_COMPLETE", "provenance_status='COMPLETE' forbidden when metadata_sha256 is unavailable.")
            if lic_status == "RIGHTS_CONFLICT_HOLD":
                add_issue("provenance_status", "PROVENANCE_HOLD_STATUS_MISMATCH", "RIGHTS_CONFLICT_HOLD cannot claim provenance_status='COMPLETE'.")

        # Dataset-specific artist policy checks (never silently fabricate or mark eligible for grouped splits)
        if isinstance(ds, str) and ds in DATASET_ARTIST_POLICY and "artist_id" not in missing_cols:
            if _is_null(artist) and DATASET_ARTIST_POLICY[ds] == "required" and elig_b is True:
                add_issue(
                    "artist_id", "MISSING_REQUIRED_ARTIST_ID",
                    f"Artist-grouped dataset {ds!r} cannot mark a track is_eligible=True while artist_id is missing.",
                )
            elif not _is_null(artist) and DATASET_ARTIST_POLICY[ds] == "unavailable_upstream":
                add_issue(
                    "artist_id", "UNVERIFIED_UPSTREAM_ARTIST_ID",
                    f"Dataset {ds!r} lacks upstream artist identifiers; verify artist_id is not fabricated.",
                    "WARNING",
                )


def validate_canonical_v2_dataframe(
    df: pd.DataFrame,
    *,
    task_type: str,
    validation_mode: str = "strict",
    normalize: bool = False,
    allow_internal_poc: bool = False,
    allow_held_datasets: bool = False,
    require_single_dataset: bool = True,
    taxonomy_registry: Mapping[str, Collection[str]] | None = None,
) -> CanonicalValidationResult:
    """Validate a Canonical Schema v2 pandas.DataFrame deterministically."""
    validator = CanonicalSchemaV2Validator(
        task_type=task_type,
        validation_mode=validation_mode,
        normalize=normalize,
        allow_internal_poc=allow_internal_poc,
        allow_held_datasets=allow_held_datasets,
        require_single_dataset=require_single_dataset,
        taxonomy_registry=taxonomy_registry,
    )
    return validator.validate_dataframe(df)


def validate_canonical_v2_record(
    record: Mapping[str, Any],
    *,
    task_type: str,
    validation_mode: str = "strict",
    normalize: bool = False,
    allow_internal_poc: bool = False,
    allow_held_datasets: bool = False,
    taxonomy_registry: Mapping[str, Collection[str]] | None = None,
) -> CanonicalValidationResult:
    """Validate a single Canonical Schema v2 record mapping deterministically."""
    validator = CanonicalSchemaV2Validator(
        task_type=task_type,
        validation_mode=validation_mode,
        normalize=normalize,
        allow_internal_poc=allow_internal_poc,
        allow_held_datasets=allow_held_datasets,
        taxonomy_registry=taxonomy_registry,
    )
    return validator.validate_record(record)


def _iter_col_series(
    df: pd.DataFrame,
    cols: list[str],
    target_name: str,
    *,
    case_insensitive: bool = False,
) -> list[pd.Series]:
    """Safely iterate matching column slices by integer position, avoiding DataFrame crashes on duplicate names."""
    if case_insensitive:
        target_norm = target_name.strip().lower()
        return [df.iloc[:, idx] for idx, name in enumerate(cols) if name.strip().lower() == target_norm]
    return [df.iloc[:, idx] for idx, name in enumerate(cols) if name == target_name]


def _detect_synthetic_fixture(df: pd.DataFrame, cols: list[str]) -> bool:
    if df.empty:
        return False
    for s in _iter_col_series(df, cols, "is_synthetic", case_insensitive=True):
        if any(_strict_bool_value(v) is True for v in s):
            return True
    for col_name in ("data_origin", "source_dataset", "label_source"):
        for s in _iter_col_series(df, cols, col_name, case_insensitive=True):
            if bool(s.dropna().astype(str).map(_contains_synthetic_marker).any()):
                return True
    for s in _iter_col_series(df, cols, "dataset_id", case_insensitive=True):
        if bool((s.dropna().astype(str).str.strip().str.lower() == "synthetic").any()):
            return True
    for col_name in ("track_id", "dataset_track_id"):
        for s in _iter_col_series(df, cols, col_name, case_insensitive=True):
            low = s.dropna().astype(str).str.strip().str.lower()
            if bool((low.str.startswith("synth_track_") | low.str.contains("synthetic")).any()):
                return True
    return False


def inspect_schema_compatibility(df: pd.DataFrame) -> SchemaCompatibilityReport:
    """Inspect a legacy or v2 DataFrame read-only without modifying files or fabricating missing fields."""
    if not isinstance(df, pd.DataFrame):
        raise CanonicalSchemaError(f"Expected pandas.DataFrame, got {type(df).__name__}.")

    cols = [str(c) for c in df.columns]
    col_set = set(cols)
    exact_dup_cols = sorted({c for c in cols if cols.count(c) > 1})
    norm_groups: dict[str, list[str]] = {}
    for col in cols:
        norm_groups.setdefault(col.strip().lower(), []).append(col)
    case_dup_cols = {k: v for k, v in norm_groups.items() if len(v) > 1 and len(set(v)) > 1}
    has_dup_cols = bool(exact_dup_cols or case_dup_cols)

    present_v2 = tuple(c for c in CANONICAL_SCHEMA_V2_COLUMNS if c in col_set)
    missing_v2 = tuple(c for c in CANONICAL_SCHEMA_V2_COLUMNS if c not in col_set)

    group_map = {
        "identity": IDENTITY_FIELDS,
        "audio": AUDIO_FIELDS,
        "labels": LABEL_FIELDS,
        "provenance_rights": PROVENANCE_RIGHTS_FIELDS,
        "eligibility_audit": ELIGIBILITY_AUDIT_FIELDS,
    }
    missing_by_group = {
        grp: [c for c in flds if c not in col_set]
        for grp, flds in group_map.items()
    }

    is_synthetic = _detect_synthetic_fixture(df, cols)

    warnings: list[str] = []
    if exact_dup_cols:
        warnings.append(f"Duplicate column names detected: {exact_dup_cols}; schema is ambiguous and incompatible.")
    if case_dup_cols:
        warnings.append(f"Case/whitespace-colliding column names detected: {case_dup_cols}; schema is ambiguous and incompatible.")

    if has_dup_cols:
        detected = "INVALID_DUPLICATE_COLUMNS"
        migratable = False
    elif is_synthetic:
        detected = "SYNTHETIC_DEMO_FIXTURE"
        migratable = False
        warnings.append("Synthetic fixture detected; MUST NOT be migrated or promoted into real Schema v2 research data.")
    elif not missing_v2:
        detected = "CANONICAL_SCHEMA_V2"
        migratable = True
    elif LEGACY_MTG_CATALOG_COLUMNS.issubset(col_set):
        detected = "MTG_HISTORICAL_CATALOG_V1"
        migratable = True
        warnings.append("Historical MTG-Jamendo catalog schema lacks audio_sha256 and file provenance hashes; leave missing values unknown rather than fabricating.")
    elif {"track_id", "dataset_id", "cache_schema_version"}.issubset(col_set):
        detected = "LEGACY_FEATURE_CACHE_V1"
        migratable = True
        warnings.append("Legacy feature cache embeds mutable split/label columns and omits v2 provenance/rights flags.")
    elif LEGACY_ADAPTER_V1_COLUMNS.issubset(col_set):
        detected = "ADAPTER_STANDARD_METADATA_V1"
        migratable = True
        warnings.append("Legacy adapter schema omits SHA-256 provenance digests, fine-grained rights booleans, and eligibility audit flags.")
    else:
        detected = "UNKNOWN_LEGACY_SCHEMA"
        migratable = False
        warnings.append("Unrecognized or partial column set; explicit adapter normalization specification required.")

    dur_series_list = _iter_col_series(df, cols, "duration_seconds")
    if dur_series_list and not df.empty and all(bool(s.isna().all()) for s in dur_series_list):
        warnings.append("All duration_seconds entries are missing/NaN; do NOT fabricate 30.0s placeholders.")

    present_legacy = tuple(c for c in sorted(col_set) if c in LEGACY_TO_V2_FIELD_MAP and c not in CANONICAL_SCHEMA_V2_FIELDS)
    known_legacy_plus_v2 = set(CANONICAL_SCHEMA_V2_COLUMNS) | LEGACY_ADAPTER_V1_COLUMNS | set(LEGACY_TO_V2_FIELD_MAP.keys()) | {"n_genre_tags", "n_instrument_tags", "n_mood_theme_tags", "n_total_tags", "is_pilot_candidate", "audio_available_locally", "data_origin", "track_title", "album_name", "release_date"}
    unknown_cols = tuple(c for c in cols if c not in known_legacy_plus_v2 and not c.startswith(("mfcc_", "chroma_", "spectral_", "tempo_", "onset_", "rms_", "zcr_")))

    preview = {
        col: {"v2_target": LEGACY_TO_V2_FIELD_MAP[col][0], "rule": LEGACY_TO_V2_FIELD_MAP[col][1]}
        for col in cols
        if col in LEGACY_TO_V2_FIELD_MAP
    }
    unavailable_prov = tuple(
        c for c in ("audio_sha256", "metadata_sha256", "dataset_version", "license_status", "derivatives_allowed", "redistribution_allowed", "provenance_status")
        if c not in col_set
    )

    compatible_with_v2 = False
    ready_for_v2_training = False
    if (len(missing_v2) == 0) and not has_dup_cols and not is_synthetic:
        if df.empty:
            compatible_with_v2 = True
            ready_for_v2_training = False
            warnings.append("Schema v2 DataFrame is empty; not ready for training.")
        else:
            ds_series = _iter_col_series(df, cols, "dataset_id")[0]
            ds_vals = sorted({str(v).strip().lower() for v in ds_series.dropna() if isinstance(v, str) and str(v).strip()})
            if len(ds_vals) != 1 or ds_vals[0] not in DATASET_TASK_TYPES:
                warnings.append(
                    f"Canonical Schema v2 semantic check failed: invalid or non-unique dataset_id set {ds_vals!r}."
                )
            else:
                inferred_task = DATASET_TASK_TYPES[ds_vals[0]]
                # One-way DAG delegation to CanonicalSchemaV2Validator (never recursive).
                audit_res = CanonicalSchemaV2Validator(
                    task_type=inferred_task,
                    validation_mode="catalog_audit",
                    allow_internal_poc=False,
                    require_single_dataset=True,
                ).validate_dataframe(df)
                compatible_with_v2 = bool(audit_res.valid)
                if not compatible_with_v2:
                    warnings.append(
                        f"Semantic Canonical Schema v2 validation failed ({audit_res.error_count} error(s): "
                        f"{list(audit_res.summary_by_error_code.keys())[:8]})."
                    )
                else:
                    train_res = CanonicalSchemaV2Validator(
                        task_type=inferred_task,
                        validation_mode="training",
                        allow_internal_poc=False,
                        require_single_dataset=True,
                    ).validate_dataframe(df)
                    ready_for_v2_training = bool(
                        train_res.valid and len(df) > 0 and train_res.eligible_record_count == len(df)
                    )
                    if not ready_for_v2_training:
                        warnings.append(
                            f"Table is not training-ready ({list(train_res.summary_by_error_code.keys())[:8]})."
                        )

    return SchemaCompatibilityReport(
        detected_schema=detected,
        compatible_with_v2=compatible_with_v2,
        migratable_with_explicit_adapter=migratable,
        ready_for_v2_training=ready_for_v2_training,
        is_synthetic=is_synthetic,
        record_count=len(df),
        present_v2_columns=present_v2,
        missing_v2_columns=missing_v2,
        missing_by_group=missing_by_group,
        present_legacy_columns=present_legacy,
        unknown_columns=unknown_cols,
        legacy_field_mapping_preview=preview,
        unavailable_provenance_fields=unavailable_prov,
        fabricated_defaults_used=False,
        non_destructive=True,
        warnings=tuple(warnings),
    )


def get_schema_v2_spec_summary() -> dict[str, Any]:
    """Return structured JSON-serializable metadata for all 31 Canonical Schema v2 fields."""
    return {
        "schema_version": CANONICAL_SCHEMA_VERSION,
        "total_fields": len(CANONICAL_SCHEMA_V2_COLUMNS),
        "groups": {
            "identity": list(IDENTITY_FIELDS),
            "audio": list(AUDIO_FIELDS),
            "labels": list(LABEL_FIELDS),
            "provenance_rights": list(PROVENANCE_RIGHTS_FIELDS),
            "eligibility_audit": list(ELIGIBILITY_AUDIT_FIELDS),
        },
        "fields": {name: spec.to_dict() for name, spec in CANONICAL_SCHEMA_V2_FIELDS.items()},
    }


def assert_no_synthetic_records(
    df: pd.DataFrame,
    *,
    dataset_id: str | None = None,
    context: str = "real_pipeline",
) -> None:
    """Fail closed if a dataset_id or DataFrame contains synthetic demonstration records/markers."""
    if dataset_id is not None and str(dataset_id).strip().lower() == "synthetic":
        raise RuntimeError(
            f"SYNTHETIC_CONTAMINATION_REJECTED in {context}: dataset_id={dataset_id!r} cannot enter real pipeline."
        )
    if not isinstance(df, pd.DataFrame) or df.empty:
        return
    cols = [str(c) for c in df.columns]
    if _detect_synthetic_fixture(df, cols):
        raise RuntimeError(
            f"SYNTHETIC_CONTAMINATION_REJECTED in {context}: synthetic markers/records detected in real pipeline input."
        )

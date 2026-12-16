# Phase 2A.7.4 — End-to-End Acceptance Criteria Specification (`Gates A–L`)

**Phase Status:** DESIGN-ONLY SPECIFICATION  
**Execution Status of Runtime Gates:** **`NOT_EXECUTED_DESIGN_ONLY`** (Runtime verification deferred to an approved Phase `2B+` implementation turn)

---

## 1. Governance Policy for Phase 2B+ Sign-Off

No future migration milestone may claim **COMPLETED / READY FOR TRAINING / RELEASED** unless EVERY applicable gate **A through L** transitions from `NOT_EXECUTED_DESIGN_ONLY` to `PASS` using reproducible runtime command output executed inside `.venv\Scripts\python.exe` (with zero fabricated datasets, zero silent synthetic fallback, and zero bypass of license locks).

---

## 2. Formal Acceptance Gate Matrix (`A–L`)

| Gate | Domain | Current Design Status | Blocking on Failure? |
|---:|---|---|---|
| **A** | Adapter Correctness | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks downstream ingestion |
| **B** | Canonical Schema v2 Validation | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks builder |
| **C** | License Filtering & Policy Enforcement | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks training & export |
| **D** | Audio Integrity Verification | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks acoustic extraction |
| **E** | Three-Layer Duplicate Detection | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks split assignment |
| **F** | Three-Pair Five-Axis Split Integrity | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks feature/model training |
| **G** | Feature Cache & Determinism | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks matrix assembly |
| **H** | Training Dataset Construction & Leakage Firewall | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks `fit()` |
| **I** | Model Training Reproducibility & Registry Isolation | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks promotion |
| **J** | Evaluation Validity & Calibration Diagnostics | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks reporting sign-off |
| **K** | End-to-End Provenance Completeness | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks release audit |
| **L** | Dashboard & UI Status Accuracy | `NOT_EXECUTED_DESIGN_ONLY` | Yes — blocks UI release readiness |

---

## 3. Detailed Gate Definitions (`A–L`)

### Gate A — Adapter Correctness (`Adapter Contract v2`)
- **Testable Requirement:** All 4 adapters (`MTGJamendoAdapter`, `GTZANAdapter`, `FMAAdapter`, `MagnaTagATuneAdapter`) implement the 8-method contract cleanly (`load_metadata`, `validate_metadata`, `normalize_metadata`, `validate_audio`, `get_labels`, `get_provenance`, `get_license_status`, `get_exclusion_report`) with zero side-effect disk writes during default read-only calls (`write_cache=False`, `read_only=True`).
- **Evidence Required:** Unit + contract tests running each adapter against minimal fixtures and verified local sources (`gtzan`, `fma_small` metadata, `magnatagatune` CSV, `mtg_jamendo` catalog) showing `0` side-effect writes and exact `eligible + excluded == total_input_records` reconciliation.
- **Pass / Fail Condition:** **PASS** iff all 8 methods adhere to SchemaValidation/AudioUnavailable/LicensePolicy exceptions and `0` rows are dropped silently. **FAIL** on any silent drop, premature split assignment inside metadata load (`GTZANAdapter.load_metadata()`), or silent cache write.
- **Failure Behavior:** Raise explicit `AdapterError` subclass (`AdapterSourceMissingError`, `SchemaValidationError`, etc.) and halt pipeline immediately.

### Gate B — Canonical Schema v2 Validation (`31 Columns` + `FORBIDDEN_MODEL_COLUMNS`)
- **Testable Requirement:** Every adapter `normalize_metadata()` output contains exact `31` Canonical Schema v2 columns (`5` Identity + `7` Audio + `5` Labels + `10` Provenance/Rights + `4` Eligibility/Audit), strictly unique non-null `<dataset_id>::<dataset_track_id>` `track_id`, nullable `None`/`pd.NA` when identity/audio metadata is absent (never `""` or fabricated `30.0s`), and all new non-acoustic columns registered in `FORBIDDEN_MODEL_COLUMNS`.
- **Evidence Required:** Schema validator run + pytest checking all 4 datasets, confirming `gtzan` sets `artist_id=None`, `provenance_status="PARTIAL_MISSING_ARTIST_ID"`, and zero fabricated durations (`GTZAN` & `MTG`).
- **Pass / Fail Condition:** **PASS** iff 100% column names, nullable dtypes, enum constraints, and leakage blocklists validate without coercion hacks.
- **Failure Behavior:** Raise `SchemaValidationError` (or `ValueError` in `select_model_features()`).

### Gate C — License Filtering & Research Governance (`Section 7 Dispositions`)
- **Testable Requirement:** Enforces binding dataset dispositions (`gtzan=INTERNAL_POC_ONLY`, `fma_small=CONDITIONAL_RESEARCH_CANDIDATE`, `magnatagatune=HOLD`, `mtg_jamendo=HISTORICAL_REFERENCE_ONLY`); `FMAAdapter.get_license_status()` accurately filters `2,809` non-derivative / ambiguous tracks (`2,786` ND/NC-ND + `23` Art Libre/Unknown/Sampling+) out of `8,000` while retaining raw `license_id` verbatim and never touching `echonest.csv`.
- **Evidence Required:** Exact row-count audit table on `fma_small` `tracks.csv` (`5,191` eligible / `2,809` excluded, `8/8` classes non-empty), negative block tests confirming `magnatagatune` & unflagged `gtzan` raise `LicensePolicyBlockedError`, and zero commercial claims in docs/UI.
- **Pass / Fail Condition:** **PASS** iff zero excluded licenses enter `is_eligible=True` and dispositions cannot be bypassed silently.
- **Failure Behavior:** Raise `LicensePolicyBlockedError`; refuse bundle persistence into `models/trained/`.

### Gate D — Audio Integrity (`src/audio/validator.py`)
- **Testable Requirement:** Every row entering feature extraction passes existence check, byte size `> 0`, `audio_sha256` match, SoundFile decode check, Librosa finite waveform check, `duration_seconds >= 10.0s` (dataset benchmark rule), and AppleDouble `._*` exclusion; sets `audio_status="PASS"` strictly for decoded files.
- **Evidence Required:** `AudioAuditResult` log per dataset proving corrupt (`jazz/jazz.00054.wav`), missing, truncated (`< 10s`), NaN/Inf, or checksum-mismatched files carry explicit `FAIL_*` / `MISSING` codes; `fma_small.zip` SHA-1 (`ade154f7...`) verified before real FMA extraction claims.
- **Pass / Fail Condition:** **PASS** iff `0` tracks with `audio_status != "PASS"` enter training features (`valid_count > 0` required to start build).
- **Failure Behavior:** Raise `AudioUnavailableError` if zero local `PASS` audio exists (never switch silently to synthetic data).

### Gate E — Duplicate Detection (`Three-Layer Pre-Split Engine`)
- **Testable Requirement:** Runs strictly **before** split assignment/validation:
  - Layer 1 (`audio_sha256`): identifies exact-byte duplicates (`duplicate_mapping.csv`), excludes ENTIRE hash group on conflicting labels (`metal.00058` vs `rock.00016` -> `CONFLICTING_LABEL_SHA`), keeps canonical rep on same-label duplicates (`GTZAN: 999 -> 997 -> 984`), and flags cross-split duplicates.
  - Layer 2 (Acoustic near-duplicates): emits `near_duplicate_candidates.csv` without silent deletion.
  - Layer 3 (`artist_id` grouping): rejects `""`/`unknown` coalescence; marks GTZAN explicitly `"NONE_MISSING_ARTIST_ID"`.
- **Evidence Required:** Deterministic SHA dedup audit on `gtzan` (`14` duplicate pairs eliminated before splitting) and `fma_small` (after MP3 availability).
- **Pass / Fail Condition:** **PASS** iff post-dedup eligible rows have zero duplicate `audio_sha256` values and zero unlogged conflicting labels.
- **Failure Behavior:** Exclude conflicting groups (`CONFLICTING_LABEL_SHA`), log exclusions, and block split generation if cross-split exact hashes remain.

### Gate F — Split Integrity (`Three-Pair Five-Axis Verification`)
- **Testable Requirement:** Verifies ALL three pairs (`train∩val`, `train∩test`, `val∩test`) on `track_id`, `dataset_track_id`, `audio_sha256`, `artist_id` (when available), and Layer-2 candidates, plus minimum class/tag support (`FMA Small` `Instrumental` `19` test minimum verified cleanly after ND removal). Assigns explicit enum `PASS_FULL_DISJOINT`, `PASS_TRACK_ONLY_NO_ARTIST_ID`, or `FAIL`.
- **Evidence Required:** Machine-generated `<dataset_id>_split_audit.json` proving `0` overlaps across all 3 pairs (`artist_disjoint_verified: false` explicitly required on `gtzan`, never omitted or coerced to `true`).
- **Pass / Fail Condition:** **PASS** iff status is `PASS_FULL_DISJOINT` (production targets) or `PASS_TRACK_ONLY_NO_ARTIST_ID` (GTZAN POC only) with `0` overlap leaks across all 3 partition pairs.
- **Failure Behavior:** Raise `SplitLeakageError` and abort build/training.

### Gate G — Feature Cache Correctness (`(audio_sha256, extractor_fingerprint)`)
- **Testable Requirement:** Unifies `project_config.yaml` (`librosa_v1_65f`) & `audio_config.yaml` (`10.0s` min dataset duration); decouples immutable `acoustic/` (`features_<fp>.parquet`, `mel_<fp>.npz`, `cache_manifest_<fp>.json`, `failed_tracks_<fp>.csv`) from `task_views/`; isolates partial `max_tracks` subsets in `partials/`; performs atomic temp-then-`os.replace` writes; verifies parquet/NPZ SHA-256 digests against manifest on load.
- **Evidence Required:** Cache invalidation test changing config parameter -> verified new `extractor_fingerprint` miss without mixing rows; partial subset test verifying full cache intact; corrupt manifest test returning `CACHE_CORRUPT`.
- **Pass / Fail Condition:** **PASS** iff zero label/split leakage enters acoustic cache, 100% cache checksums match manifest, and partial runs never overwrite full caches.
- **Failure Behavior:** Flag `CACHE_CORRUPT` or recompute versioned cache cleanly; never silently mix extractor versions.

### Gate H — Training Dataset Construction & Leakage Firewall (`TrainingDatasetBuilder`)
- **Testable Requirement:** Executes 15-step build returning aligned `(X_train/val/test, mel_train/val/test, y_train/val/test)`; enforces `select_model_features()` (`65` non-boolean `FEATURE_NAMES`) on every split matrix; applies `non_empty_mask` identically across `X`, `mel`, and `y` in `multi_label` (`multilabel.py`); freezes `train`-only vocabularies/encoders/scalers; prohibits silent `synthetic_demo=False` fallback.
- **Evidence Required:** Negative leakage tests (injecting `primary_label`, `audio_size_bytes`, boolean columns, Schema v2 metadata cols, or NaN/Inf) raising explicit errors; positive end-to-end build audit matching `dataset_track_id` counts.
- **Pass / Fail Condition:** **PASS** iff `100%` of train/val/test inputs satisfy non-bool `FEATURE_NAMES`, row alignment matches `(track_id, audio_sha256)` 1:1, and missing audio raises `AudioUnavailableError`.
- **Failure Behavior:** Raise `AlignmentError`, `TaskMismatchError`, `SyntheticSubstitutionError`, or `ValueError` fail-closed.

### Gate I — Model Training Reproducibility & Registry Isolation
- **Testable Requirement:** Fixed `seed=42` produces deterministic metrics within numeric tolerance on identical hardware/package versions; `MelSpectrogramMLP` never disappears silently when `extract_mel=True`; `DummyPriorBaseline_OVR` keeps fixed `0.5` threshold (`multilabel.py` & `benchmark.py` aligned); validation-only tuning; `gtzan` & POC runs write exclusively under `models/experiments/`, never `models/trained/`.
- **Evidence Required:** Repeat-run determinism comparison (`diff == 0` on predictions/metrics under identical env), alignment-error test for incomplete `mel_npz`, baseline-threshold assertion test (`all(t == 0.5)` for `DummyPriorBaseline_OVR`), and path-routing test blocking `gtzan` promotion.
- **Pass / Fail Condition:** **PASS** iff deterministic repeat run succeeds, baseline threshold parity holds, and `models/trained/` remains empty of unpromoted/POC/HOLD models.
- **Failure Behavior:** Raise `AlignmentError` or `LicensePolicyBlockedError` prior to `save_verified_model_bundle()`.

### Gate J — Evaluation Validity & Calibration Diagnostics
- **Testable Requirement:** Task A reports single-label metrics + full `classification_report` dict; Task B reports full multi-label suite including **`jaccard_score`**, `pr_curves`, `threshold_sensitivity`, and held-out **`bootstrap_metric_intervals`**; probability reliability diagnostics (`calibration_curve`, `brier_score_loss`, `ECE`, signed margin/residual checks) run on `validation`/`test` ONLY; zero OLS `y = ax + b` or `RMSE/R²` computations on nominal genre labels.
- **Evidence Required:** Unit + integration checks verifying output schemas, monotonic PR array shapes, held-out-only bootstrap isolation, and Brier/ECE finiteness on `[0, 1]`.
- **Pass / Fail Condition:** **PASS** iff all required task metrics, CIs, and calibration artifacts populate non-empty finite values and invalid regression targets remain blocked.
- **Failure Behavior:** Fail metric validation test loudly without returning partial bogus scores.

### Gate K — Provenance Completeness & Artifact Integrity
- **Testable Requirement:** Every saved `model_bundle.joblib`, `model_config.json`, `evaluation_report.json`, and `model_provenance.json` carries ALL 14 provenance fields plus verified `artifact_sha256`; `src/reporting/generator.py` parameterizes dataset identity cleanly (eliminating `OFFICIAL_COMMIT_SHA` contamination on non-MTG or synthetic outputs); historical `data/` and `outputs/` MTG artifacts remain untouched.
- **Evidence Required:** JSON schema + SHA-256 verification test reading persisted model sidecars + synthetic export provenance files (`provenance_record["dataset_version"] != MTG_OFFICIAL_COMMIT_SHA` when non-MTG).
- **Pass / Fail Condition:** **PASS** iff 14/14 fields non-null (unless dataset caveat explicitly nullable), `artifact_sha256` matches `.joblib` bytes identically, and historical MTG files retain original hashes.
- **Failure Behavior:** Reject promotion/export persistence and surface exact missing provenance keys.

### Gate L — Dashboard & UI Correctness (`Streamlit Multi-Page Consistency`)
- **Testable Requirement:** Global banners (`status.py`, `sidebar.py`, `page_helpers.py`, `backup_datasets.py`) consume unified `dataset_status_service.py` counters dynamically (zero hardcoded `55701`, `36728`, `55609`); stale `extractor_fingerprint` / `manifest_sha256` caches disable downstream inference/training UI triggers with `"STALE CACHE DETECTED"`; UI visibly segregates `[EXPERIMENTAL / POC]` (`models/experiments/`) vs verified `models/trained/`; `synthetic_demo` requires explicit toggle/disclosure; zero regressions across existing 15 AppTest routes & Vietnamese UI copy.
- **Evidence Required:** Streamlit AppTest suite (`tests/dashboard/test_streamlit_smoke.py` + new multi-source UI tests) passing across empty/blocked, stale-cache, POC-experiment, and synthetic-opt-in states.
- **Pass / Fail Condition:** **PASS** iff zero uncaught exceptions across all 15 routes, zero fabricated numbers, and zero silent synthetic displays without `render_synthetic_warning_banner()`.
- **Failure Behavior:** Render `BLOCKED` / `STALE CACHE` diagnostic banner and disable action triggers cleanly.

# Phase 2A.7.4 — Training Architecture & Migration Specification: Final Report

**Project:** MusicScope AI (`D:\CSA\MusicScope AI`)  
**Phase:** `PHASE 2A.7.4` — Architecture & Migration Specification (**DESIGN-ONLY**)  
**Branch / HEAD:** `phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`  
**Deployment Scope:** **`RESEARCH`** (Academic research, education, experimentation, and portfolio demonstration)

---

## 1. Executive Summary & Final Classification

### Final Verdict: **`DESIGN_COMPLETE`**

Phase `2A.7.4` has produced a complete, codebase-grounded architectural specification converting Phases `2A.7.2` and `2A.7.3` findings into an implementable, dataset-independent training and evaluation blueprint across **9 design documents**.

> [!IMPORTANT]
> **Critical Scope Clarification:** `DESIGN_COMPLETE` certifies completeness and internal consistency of the **architectural specification only**. **Zero application code, tests, caches, datasets, or models were modified or executed in Phase 2A.7.4.** All runtime acceptance gates (`Gates A–L`) remain strictly **`NOT_EXECUTED_DESIGN_ONLY`**, and any Phase `2B+` code implementation, FMA audio acquisition, or rights resolution requires explicit owner authorization before beginning.

---

## 2. Immutable Baseline & Non-Mutation Confirmation

Verified prior to writing any specification file (and re-verified at closing check):
- **Repository Root & Branch:** `D:\CSA\MusicScope AI`, branch `phase-8-accuracy-reliability`, `HEAD` `73f7ac27ff444595f909bdb3351f3645da25230a`.
- **Working Tree Preservation:** Exact pre-existing Phase `2A` / `2A.1` / `2A.7.x` baseline (`22` tracked modified files + `3` untracked paths including `reports/multisource/`, totaling `25` entries; `0` staged changes, `git diff --check` exit `0`).
- **Protected Archive Integrity:**
  - `dist/MusicScope_AI_Complete.zip`: `1,500,082` bytes (`2026-12-12 15:14:09`), SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` (exact match).
  - `dist/MusicScope_AI_SHA256.txt`: `94` bytes, SHA-256 `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243` (verbatim content confirmed).
- **Protected Exclusions Maintained:** No edits to Python source files, tests, YAML/JSON/Parquet data, existing reports (`phase-2a`, `phase-2a.1`, `phase-2a7-3`, `phase-2a7-3-verification`), `models/`, `outputs/`, worktrees, `PR #5`, or `D:\Terra_ai`. No external downloads, model training, or `scripts/package_release.py` executions occurred.

---

## 3. Deliverable Index (`9` Documents in `reports/multisource/phase-2a/phase-2a7-4/`)

| # | Document | Primary Scope Covered |
|---:|---|---|
| **1** | [`PHASE_2A7_4_ARCHITECTURE_DECISIONS.md`](./PHASE_2A7_4_ARCHITECTURE_DECISIONS.md) | Evidence taxonomy, Task A/Task B dual separation (`single_label` vs `multi_label`), binding Section 7 Dataset Dispositions, Section 13 UI & reporting decoupling |
| **2** | [`PHASE_2A7_4_CANONICAL_SCHEMA_V2.md`](./PHASE_2A7_4_CANONICAL_SCHEMA_V2.md) | 31-column Canonical Schema v2 (Identity `5`, Audio `7`, Labels `5`, Provenance/Rights `10`, Eligibility/Audit `4`), leakage firewall extensions (`FORBIDDEN_MODEL_COLUMNS`), legacy field mapping |
| **3** | [`PHASE_2A7_4_ADAPTER_CONTRACT.md`](./PHASE_2A7_4_ADAPTER_CONTRACT.md) | Standardized 8-method Adapter Contract v2, fail-closed exception hierarchy, zero silent side-effect/fallback guarantees, per-dataset Phase `2B+` remediation specs |
| **4** | [`PHASE_2A7_4_TRAINING_DATASET_BUILDER.md`](./PHASE_2A7_4_TRAINING_DATASET_BUILDER.md) | `TrainingDatasetConfig`, strict task/disposition validation, 15-step deterministic pipeline, `BuiltTrainingDataset` payload schema |
| **5** | [`PHASE_2A7_4_SPLIT_AND_DEDUP_SPECIFICATION.md`](./PHASE_2A7_4_SPLIT_AND_DEDUP_SPECIFICATION.md) | Three-layer pre-split duplicate strategy (exact SHA + conflicting-label exclusion; Layer-2 near-duplicate review; Layer-3 artist grouping), 3-pair 5-axis split audit |
| **6** | [`PHASE_2A7_4_FEATURE_CACHE_SPECIFICATION.md`](./PHASE_2A7_4_FEATURE_CACHE_SPECIFICATION.md) | Separation of immutable `(audio_sha256, extractor_fingerprint)` acoustic cache from mutable `task_views/`, stale-cache invalidation, subset isolation, atomic writes, 16 kHz SR policy |
| **7** | [`PHASE_2A7_4_MODEL_EVALUATION_SPECIFICATION.md`](./PHASE_2A7_4_MODEL_EVALUATION_SPECIFICATION.md) | Training determinism, `MelSpectrogramMLP` alignment error fix, `DummyPriorBaseline_OVR` threshold fairness, full Task A/B metrics (`jaccard_score`, CIs, PR), Calibration vs Regression spec, 14-field provenance, `experiments/` vs `trained/` promotion gates |
| **8** | [`PHASE_2A7_4_ACCEPTANCE_CRITERIA.md`](./PHASE_2A7_4_ACCEPTANCE_CRITERIA.md) | Quantitative pass/fail acceptance gates **A through L** (explicitly `NOT_EXECUTED_DESIGN_ONLY`) |
| **9** | [`PHASE_2A7_4_FINAL_REPORT.md`](./PHASE_2A7_4_FINAL_REPORT.md) | This consolidated architecture summary, implementation backlog, open assumptions, and final verdict |

---

## 4. Five-Category Evidence Classification Summary

### A. `VERIFIED EXISTING BEHAVIOR`
- `src/classification/benchmark.py` already separates `single_label` vs `multi_label`, `select_model_features()` + `assert_numeric_non_boolean_features()` guard `65` numeric `FEATURE_NAMES`, and `models/experiments/gtzan/` already exists (`2026-12-05T09:54:50Z`).
- Critical verified defects require remediation before production migration:
  1. `MTGJamendoAdapter.load_metadata():85` fails duration parsing (`NaN`); `GTZANAdapter.load_metadata():166` fabricates `30.0s` & (`:182-188`) assigns splits BEFORE deduplicating `14` exact-SHA duplicate pairs (`7` cross-split pairs + `metal.00058` == `rock.00016` label conflict).
  2. `FMAAdapter` omits ND/NC-ND license filtering (`2,786` ND + `23` ambiguous/Art Libre/Unknown out of `8,000` `tracks.csv` rows) and `inspect_status():219-223` omits `train∩val`, `val∩test`, and audio-SHA checks.
  3. `configs/project_config.yaml:47` (`librosa_v1_61f`), `pipeline.py:258` (`1.0s` min duration vs `10.0s` in `audio_config.yaml`), and `pipeline.py:309-319` (`(track_id, size, schema)` cache key) are inconsistent and permit silent partial overwrites (`L354-355`).
  4. `benchmark.py:89-104` silently drops `MelSpectrogramMLP` on one missing Mel ID; `L437` unfairly optimizes thresholds on `DummyPriorBaseline_OVR`; `metrics.py` omits `jaccard_score`, `brier_score`, `calibration_curve`, and `benchmark.py` omits multi-label PR/threshold/CI outputs and `14`-field artifact provenance.
  5. `src/config.py:103-130`, `analytics_service.py:132-140`, `src/reporting/generator.py:32` (`OFFICIAL_COMMIT_SHA`), `src/classification/multilabel.py:208`, and UI helpers hardcode MTG metrics, paths, and banners.
  6. Zero predictive regression helpers (`mean_squared_error`, `r2_score`, `LinearRegression`) or probability calibration curves (`calibration_curve`, `brier_score_loss`) exist today anywhere in `src/` or `pages/`.

### B. `PROPOSED ARCHITECTURE`
- Unified **31-column Canonical Schema v2** enforcing zero-fabrication defaults and complete rights lineage.
- Strict **dual-task architecture**: shared raw acoustic cache & adapter contract; strictly isolated target encodings, split policies, threshold tuning (`multi_label` validation-only; baseline locked at `0.5`), task metrics, and `experiments/<dataset>/<task>/` vs `trained/<dataset>/<task>/` registries.
- **Three-layer pre-split deduplication** (`audio_sha256` exact match + full conflicting-group drop -> non-silent cosine/spectral Layer-2 candidate log -> verified `artist_id` grouping).
- **Immutable `acoustic/` vs mutable `task_views/` cache separation** keyed by `(audio_sha256, extractor_fingerprint)`.
- **Scientific evaluation correction:** Explicit rejection of linear regression `y = ax + b` / `RMSE` / `R²` on discrete genre classes in favor of proper probability reliability (`calibration_curve` vs `y=x`, `brier_score_loss`, ECE, margin & PR diagnostics), reserving linear regression strictly for potential future continuous targets.

### C. `UNRESOLVED ASSUMPTION` (External Data & Rights — Must Close Before Training)
1. **`fma_small` Local Audio & Post-ND Balance:** `fma_small.zip` (~`7.15 GiB`, official SHA-1 `ade154f7...`) has `0` MP3 files on disk currently; exact verified decode count and post-`2,809`-exclusion class support (projected `Instrumental` test count `= 19`) remain empirically unverified locally until downloaded and decoded with SoundFile/Librosa.
2. **`magnatagatune` Governance & Rights:** Remains on **`HOLD`** pending explicit resolution of `RESEARCH_ONLY_ATTRIBUTION` license conflict, documented artist-count discrepancy, `16,000 Hz` sample-rate validation strategy, and real audio acquisition.
3. **`mtg_jamendo` Audio Blocking:** Remains **`HISTORICAL_REFERENCE_ONLY`** while `0` verified local MP3s exist (`audio_status = BLOCKED`).
4. **`gtzan` Permanent POC Boundary:** Permanently bounded to **`INTERNAL_POC_ONLY`** / `models/experiments/` due to `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` and missing `artist_id` metadata (artist-independent generalization permanently unprovable on GTZAN).

### D. `REQUIRED IMPLEMENTATION` (Targeted Backlog for Approved Phase 2B+)
1. Extend `FORBIDDEN_MODEL_COLUMNS` (`src/preprocessing/dataset_builder.py`) and unify config defaults (`project_config.yaml`, `audio_config.yaml`).
2. Implement Canonical Schema v2 + 8-method Adapter Contract v2 across `base_adapter.py`, `gtzan_adapter.py`, `fma_adapter.py`, `mtg_adapter.py`, `magnatagatune_adapter.py` (fixing `gtzan` split ordering/hardcoded `30.0s`, `fma` ND filter/split-pair checks/`write_cache=False`, `mtg` `"duration_seconds"` key).
3. Implement `DeduplicationEngine`, 3-pair 5-axis `SplitManager`, and `(audio_sha256, extractor_fingerprint)` immutable cache + atomic commits in `src/feature_extraction/pipeline.py` and `src/validation/splits.py`.
4. Implement `src/preprocessing/training_dataset_builder.py` (`TrainingDatasetBuilder`).
5. Patch `src/evaluation/metrics.py` (`jaccard_score`, `brier_score_loss`, `calibration_curve`, ECE, `classification_report` parity), `src/classification/benchmark.py` (fail-closed Mel alignment, `DummyPriorBaseline_OVR` `0.5` lock, multi-label CIs/PR/sensitivity, 14-field provenance, tier/task directory segregation), and decouple `src/classification/multilabel.py`.
6. Implement `src/services/dataset_status_service.py` and migrate `src/reporting/generator.py:32`, `src/config.py`, `analytics_service.py`, `dashboard/components/*`, and Streamlit pages off hardcoded MTG constants.

### E. `REQUIRED RUNTIME EVIDENCE` (For Any Future Phase 2B+ Sign-Off)
- Passing execution logs inside `.venv\Scripts\python.exe` covering all **Acceptance Gates A–L** (`PHASE_2A7_4_ACCEPTANCE_CRITERIA.md`), updated contract/leakage/cache/calibration/UI unit & integration tests, zero `pip check` issues, and reproducible re-verification of protected ZIP/phase evidence hashes.

---

## 5. Recommended Phase 2B Implementation Sequence (Pending Owner Authorization)

1. **Step 2B-1 (Foundation & Guards):** Config harmonization + Schema v2 validator + extended `FORBIDDEN_MODEL_COLUMNS` + `Adapter Contract v2` exceptions & unit tests.
2. **Step 2B-2 (Data & Governance Fixes):** Patch `GTZANAdapter` (dedup-before-split, remove `30.0s`, `read_only=True`), `FMAAdapter` (conservative ND filter, 3-pair split audit), `MTGJamendoAdapter` (`duration_seconds`), retaining `MagnaTagATuneAdapter` at `HOLD`.
3. **Step 2B-3 (Immutable Cache & Split Engine):** Implement `(audio_sha256, extractor_fingerprint)` cache + atomic writes + 3-layer pre-split dedup + 3-pair split audit JSON.
4. **Step 2B-4 (Builder, Benchmark & Calibration):** Implement `TrainingDatasetBuilder`, patch `benchmark.py` / `multilabel.py` / `metrics.py` (Jaccard, calibration, CIs, fail-closed Mel, 14-field provenance, tier/task registries), and re-run GTZAN **internal POC** baseline (`models/experiments/gtzan/single_label/`) cleanly to empirically verify dedup-before-split impact.
5. **Step 2B-5 (Conditional FMA Small Acquisition — Requires Separate Owner Confirmation):** Download verified `fma_small.zip`, check official SHA-1, validate local MP3 decode + post-ND class support + cross-split audio SHA-256 = `0`, then decide `models/trained/fma_small/single_label/` eligibility.
6. **Step 2B-6 (Dashboard & Reporting Decoupling):** Deploy `dataset_status_service.py`, remove hardcoded MTG numbers / `OFFICIAL_COMMIT_SHA` leakage, run 15-route AppTest regression suite.

---

## 6. Closing Release & Next-Phase Statement

- **Current Phase Status:** **`DESIGN_COMPLETE`** (9/9 deliverables authored strictly as design documents; zero baseline/source/archive mutations).
- **Phase 2B Authorization:** **NOT STARTED.** Implementation, dataset downloads, cache rebuilds, or model retraining MUST wait for explicit written instruction from the project owner.

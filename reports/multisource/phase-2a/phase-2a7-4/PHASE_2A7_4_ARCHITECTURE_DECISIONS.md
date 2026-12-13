# Phase 2A.7.4 — Architecture Decisions, Dataset Disposition & UI/Reporting Migration

**Phase Status:** DESIGN-ONLY SPECIFICATION (Zero source/data mutations)  
**Repository:** `D:\CSA\MusicScope AI` (`phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`)  

---

## 1. Purpose & Evidence Classification Discipline

Every technical claim in Phase `2A.7.4` distinguishes five evidence classes explicitly:
1. **`VERIFIED EXISTING BEHAVIOR`:** Observed directly in current source code or runtime probes (`.venv\Scripts\python.exe`).
2. **`PROPOSED ARCHITECTURE`:** Target design specified for Phase `2B+` implementation.
3. **`UNRESOLVED ASSUMPTION`:** External data, audio archive, or rights condition not yet closed.
4. **`REQUIRED IMPLEMENTATION`:** Exact code/config edits deferred to an approved Phase `2B+` turn.
5. **`REQUIRED RUNTIME EVIDENCE`:** Mandatory executed tests/audits required before marking Phase `2B+` complete.

---

## 2. Core Architectural Decision — Dual-Task Separation (`single_label` & `multi_label`)

### Verified Existing Behavior
- `src/data/adapters/dataset_registry.py:16-85` and `configs/datasets/datasets_registry.yaml` define distinct native `task_type` (`single_label` vs `multi_label`) and distinct `taxonomy_name` per dataset with `cross_taxonomy_comparable: False`.
- `src/classification/multilabel.py:193-301` (`train_and_evaluate_multilabel_suite`) executes **only** multi-label classification, expects MTG-style column `"genre_tags"`, and gates real runs on `src/config.py:75-142` (`inspect_platform_status().audio_status == "VERIFIED"`).
- `src/classification/benchmark.py:180-556` (`run_dataset_benchmark`) already branches between `"single_label"` (`LabelEncoder`, `evaluate_single_label_predictions`) and `"multi_label"` (`encode_multilabel_targets`, `evaluate_multilabel_predictions`), but lacks multi-label `pr_curves`, `threshold_sensitivity`, `jaccard_score`, `calibration`, and threshold-fairness on `DummyPriorBaseline_OVR` (`L437`).

### Proposed Architecture — Shared Core Infrastructure vs Unshared Task Boundaries

| Component | Shared Across Both Tasks? | Isolation Rules (`single_label` vs `multi_label`) |
|---|---|---|
| Dataset Adapters (`BaseDatasetAdapter` v2) | **Shared interface** | Dataset implementations remain isolated; `task_type` and `taxonomy_name` immutable per dataset descriptor (`configs/datasets/datasets_registry.yaml`). |
| Audio Validation (`src/audio/validator.py`) & Feature Extractor (`src/feature_extraction/extractor.py`) | **Shared** | Produces purely acoustic `FEATURE_NAMES` (`65` descriptors) + optional log-Mel tensors `(64, 128)`. Zero label coupling. |
| Immutable Acoustic Cache (`data/processed/cache/<dataset_id>/acoustic/`) | **Shared per `dataset_id`** | Keyed strictly by `(audio_sha256, extractor_fingerprint)`. NEVER shares rows across datasets or tasks. |
| Target Schemas (`primary_label` vs `labels`) | **UNSHARED** | `single_label` requires strictly `len(labels) == 1` matching `primary_label`. `multi_label` permits normalized list/collection (`len >= 0`), preserving empty/out-of-vocab tracks in audit logs without silently coercing multi-label rows into `primary_label`. |
| Label Encoding | **UNSHARED** | `single_label`: deterministic `LabelEncoder` on train classes. `multi_label`: closed-set vocabulary built STRICTLY on `train` with configured `min_label_frequency` + `taxonomy_version` + `MultiLabelBinarizer`. |
| Splits & Stratification | **Task-aware** | `single_label`: group by `artist_id` (if available) or stratified on `primary_label`. `multi_label`: group by `artist_id` (required for `MTG` & `Magna`) preserving train vocabulary support + validation/test label coverage. Never share split manifests across tasks/datasets. |
| Validation Threshold Tuning | **`multi_label` ONLY** | `single_label` uses `argmax`/`predict` over mutually exclusive classes. `multi_label` tunes per-label binary thresholds STRICTLY on `validation` probabilities (`tune_thresholds_on_validation`); `DummyPriorBaseline_OVR` stays fixed at `0.5` (never privileged threshold optimization). |
| Evaluation Metrics & Plots | **UNSHARED** | **Task A (`single_label`):** Accuracy, Balanced Accuracy, Macro Precision/Recall/F1, Weighted F1, per-class P/R/F1, $C \times C$ confusion matrix, classification report.<br>**Task B (`multi_label`):** Micro/Macro/Weighted F1, Micro/Macro Precision & Recall, Hamming Loss, **Jaccard Score**, mAP (where probabilities finite), per-label P/R/F1/AP, PR curves, validation threshold sensitivity, held-out row-bootstrap CIs (`bootstrap_metric_intervals`). |
| Model Registries (`models/experiments/` vs `models/trained/`) | **Task & Tier Segregated** | Subpaths `models/<tier>/<dataset_id>/<task_type>/`. Experimental/POC artifacts NEVER promoted to `models/trained/` without passing Section 14 gates. |

### Required Implementation & Runtime Evidence
- Implement canonical schema v2 alignment, multi-label `jaccard_score` & `pr_curves` parity in `benchmark.py` / `metrics.py`, and decouple `multilabel.py` from `inspect_platform_status()` MTG gate.
- Verify dual-task non-interference via cross-task unit and integration tests (`test_ml_benchmark_and_single_label.py`, new task-isolation tests).

---

## 3. Formal Dataset Disposition (Section 7 Governance)

Statuses below are **binding governance classifications** based on Phase `2A.7.3` runtime verification; **do not alter without new verified evidence and explicit owner approval**:

| `dataset_id` | Formal Disposition | Verified Empirical Basis | Mandatory Operational & Technical Rules |
|---|---|---|---|
| **`gtzan`** | **`INTERNAL_POC_ONLY`** | `999` valid WAVs (`22,050 Hz`), `1` corrupt (`jazz/jazz.00054.wav`), `14` exact-SHA duplicate pairs (`7` cross-split pairs + `1` cross-label conflict `metal.00058` == `rock.00016` observed in `features.parquet`), zero `artist_id`, `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`. | 1. Fix `GTZANAdapter` to run byte-SHA deduplication & conflict removal **before** split assignment (`984` clean tracks).<br>2. Record missing `artist_id` (`artist_disjoint_verified = False`) and Sturm (2013) caveats in every split & model artifact.<br>3. Never distribute GTZAN audio/models publicly or imply open copyright.<br>4. Store artifacts ONLY in `models/experiments/gtzan/`, never `models/trained/`. |
| **`fma_small`** | **`CONDITIONAL_RESEARCH_CANDIDATE`** | `8,000` `tracks.csv` rows verified, `2,309` artists, `0` cross-split overlaps (`6400/800/800`), official metadata ZIP SHA-1 verified, **`2,786` ND/NC-ND + `23` Art Libre/Unknown/Sampling+ tracks unfiltered by current `FMAAdapter`** (`5,191` Non-ND CC/CC0/PD tracks remain across all `8` classes), **`0` local MP3s**. | 1. Verify `fma_small.zip` (~7.15 GiB) presence & SHA-1 (`ade154f7...`) locally before audio readiness claim.<br>2. Enforce approved CC Non-ND filter excluding `ND`/`NC-ND` & ambiguous licenses (`2,809` excluded) and track attribution metadata.<br>3. Revalidate all 3 split pairs & post-filter class balance (`Instrumental` test drops to `19`) + run audio SHA-256 cross-split check.<br>4. Never use `echonest.csv` (Spotify provenance prohibition) or assume metadata CC BY 4.0 overrides track-level CC licenses. |
| **`magnatagatune`** | **`HOLD`** | `25,863` -> `21,642` clean clips (`4,221` zero-tag), `230` artists, `GroupShuffleSplit` `0` overlaps vs `45`-artist folder leak, `0` local MP3s, `16,000 Hz` SR vs `22.05 kHz` extractor, unresolved license conflict (`RESEARCH_ONLY_ATTRIBUTION` vs doc claims) & artist-count discrepancy. | 1. Do NOT train production or active migration benchmarks on MagnaTagATune until license conflict, artist-count provenance discrepancy, and local audio SHA chain close.<br>2. If activated later, handle `16,000 Hz` Nyquist boundary explicitly. |
| **`mtg_jamendo`** | **`HISTORICAL_REFERENCE_ONLY`** | `metadata_catalog.parquet` (`55,609`), `split_audit.json` (`25` cross-split SHA groups / `62` tracks), `0` local MP3s (`audio_status=BLOCKED`), `MTGJamendoAdapter.load_metadata()` duration `NaN` defect (`L85`). | 1. Preserve ALL `data/raw/`, `data/metadata/`, `data/splits/split_audit.json`, `data/manifests/mtg_jamendo_manifest.json`, and `outputs/{charts,tables,reports}/` read-only.<br>2. Never relabel MTG outputs as synthetic or backup datasets.<br>3. Remove hardcoded MTG assumptions (`src/config.py`, `analytics_service.py`, `generator.py`, UI banners) only in approved Phase `2B+`. |

---

## 4. Dashboard & Reporting Migration Specification (Section 13)

### Verified Existing Defects in Dashboard & Reporting Callers
1. `src/config.py:103-130` (`inspect_platform_status`) hardcodes MTG constants (`55701`, `36728`, `55609`, `raw_30s_audio-10.tar`) and scans only `RAW_AUDIO_DIR`/`AUDIO_PILOT_DIR` & `TRAINED_MODELS_DIR`.
2. `src/services/analytics_service.py:132-140` (`get_feature_dataset_for_page`) reads exclusively `data/processed/music_features.parquet` -> `"MTG_JAMENDO_VERIFIED_PILOT"` else synthetic.
3. `src/reporting/generator.py:32` (`build_provenance_record`) stamps `"dataset_version": OFFICIAL_COMMIT_SHA` (`cafd8e20c2...`) for **all** provenance sidecars (contaminating even `synthetic_*_provenance.json`).
4. `app.py`, `dashboard/components/sidebar.py:31-37`, `dashboard/components/status.py:11-53`, `dashboard/components/page_helpers.py:23-45`, `pages/01, 02, 03, 04, 08, 09, 10, 11, 12, 13, 14` hardcode MTG labels, counters, or warning copy, while `render_backup_ml_section()` (`backup_datasets.py`) resides isolated at the bottom of `01`/`03`/`08`/`09`.

### Proposed Shared Dataset Status & Reporting Architecture
1. **Unified Dataset Status Service (`src/services/dataset_status_service.py`):**
   - Exposes `get_active_dataset_status(dataset_id: str | None = None) -> DatasetRuntimeStatus` reading live manifests (`data/manifests/<dataset_id>_training_manifest.json`), feature cache status (`extraction_status.json`), split audit status (`<dataset_id>_split_audit.json`), and tier-scoped model status (`models/trained/<dataset_id>/` vs `models/experiments/<dataset_id>/`).
   - Returns **exact computed counts** (never hardcoded `55701` / `36728` / `55609`) plus explicit origin enum: `REAL_VERIFIED_RESEARCH`, `INTERNAL_POC_EXPERIMENT`, `HISTORICAL_REFERENCE_AUDIO_BLOCKED`, or `SYNTHETIC_DEMO_ONLY`.
   - Zero silent fallback: if real features or model bundles for selected `dataset_id` do not exist, UI banners display `BLOCKED` and require explicit user opt-in for `synthetic_demo` mode (preserving `render_synthetic_warning_banner()`).
2. **Stale Cache Protection & Model Promotion Distinction in UI (`dashboard/components/backup_datasets.py`, `pages/03`, `08`, `09`):**
   - Before displaying cached feature plots or metrics, verify `extraction_status.json["extractor_fingerprint"]` matches active config AND `dataset_manifest_sha256` matches current split/license manifest; if mismatched, render `"STALE CACHE DETECTED — RECOMPUTATION REQUIRED"` and disable downstream training/scoring buttons.
   - Distinguish `models/experiments/<dataset_id>/` visually with a persistent badge **`[EXPERIMENTAL / POC — NOT PROMOTED TO PRODUCTION]`**; allow verified production view ONLY for bundles present in `models/trained/<dataset_id>/`.
3. **Provenance-Aware Report Interface (`src/reporting/generator.py`, `src/services/research_report_generator.py`):**
   - Parameterize `build_provenance_record(artifact_name, data_status, dataset_id, dataset_version, origin_classification, manifest_sha256, extractor_fingerprint, license_status, config_snapshot)` so NO export inherits MTG's `OFFICIAL_COMMIT_SHA` unless `dataset_id == "mtg_jamendo"`.
   - Preserve MTG historical summary section in `11_Research_FAQ.py` & `research_report_generator.py` clearly labeled `[HISTORICAL MTG-JAMENDO BASELINE]`.

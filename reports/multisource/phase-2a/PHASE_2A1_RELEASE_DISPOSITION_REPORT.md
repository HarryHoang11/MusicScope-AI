# PHASE 2A.1 — RELEASE CONTENT DISPOSITION REPORT

**Audit date:** 2026-12-12  
**Repository:** `D:\CSA\MusicScope AI`  
**Branch / HEAD:** `phase-8-accuracy-reliability` / `73f7ac27ff444595f909bdb3351f3645da25230a`  
**Target:** `dist/MusicScope_AI_Complete.zip`  
**Final verdict:** `INCONCLUSIVE — HOLD`

## Executive disposition

The ZIP is structurally intact. No raw audio, dataset archive, backup payload, GTZAN/MSD/OpenMIC data, model weights, or model bundle was found. No affirmative evidence of a prohibited dataset payload was found. This does not authorize release: dataset-derived metadata and aggregates lack sufficient artifact-level provenance/permission evidence; the archive includes internal machine/workflow material; and no root `LICENSE` entry is present to establish a software redistribution license.

All 273 ZIP entries are individually listed in Appendix A.

| Disposition | Entries | Meaning |
|---|---:|---|
| `PUBLIC_RELEASE` | 165 | No dataset-content issue identified here; includes clearly synthetic exports. Not a software-license opinion. |
| `PUBLIC_RELEASE_WITH_ATTRIBUTION` | 12 | Source/project context must retain attribution and synthetic warnings. |
| `RESEARCH_ONLY` | 0 | Incomplete evidence is classified as HOLD, not assumed research-only permission. |
| `INTERNAL_ONLY` | 77 | Development/audit/operational records or unverified status artifacts; exclude from public package as-is. |
| `HOLD — INSUFFICIENT EVIDENCE` | 19 | Dataset-derived metadata/aggregates with unresolved rights, provenance, or count lineage. |

No affirmative evidence supports `FAIL`; no evidence supports a verified or conditional release either. No remediation was performed.

## 1. Initial environment, Git, and ZIP integrity

Initial branch and HEAD match the expected values. The worktree was already dirty before this audit; exact initial `git status --short`:

```text
 M .gitignore
 M dist/MusicScope_AI_SHA256.txt
 M outputs/exports/ephemeral_audio_features_provenance.json
 M outputs/exports/synthetic_classification_comparison_provenance.json
 M outputs/exports/synthetic_correlations_fdr_provenance.json
 M outputs/exports/synthetic_descriptive_stats_provenance.json
 M outputs/exports/synthetic_kmeans_assignments_provenance.json
 M outputs/exports/synthetic_per_label_evaluation_provenance.json
 M pages/13_Music_Similarity.py
 M scripts/package_release.py
 M src/classification/benchmark.py
 M src/classification/multilabel.py
 M src/clustering/kmeans_pipeline.py
 M src/dimensionality_reduction/pca_pipeline.py
 M src/preprocessing/dataset_builder.py
 M src/services/music_similarity.py
 M src/services/research_report_generator.py
 M tests/leakage/test_split_leakage.py
 M tests/unit/test_ml_benchmark_and_single_label.py
 M tests/unit/test_music_similarity.py
 M tests/validation/test_similarity_and_analytics_validation.py
 M tests/validation/test_statistical_edge_cases_phase8_1.py
?? .github/modernize/
?? reports/multisource/
?? tests/unit/test_release_packaging.py
```

The checksum file was already modified at audit start. Initial archive observations:

| Check | Result |
|---|---|
| ZIP exists / size | Yes / 1,500,082 bytes |
| ZIP modification time | `2026-12-12T15:14:09.2014297+07:00` |
| ZIP SHA-256 | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` |
| Checksum file | `dist/MusicScope_AI_SHA256.txt`; digest matched ZIP |
| Entries / uncompressed / compressed bytes | 273 / 2,801,128 / 1,460,582 |
| `ZipFile.testzip()` | PASS |
| Duplicate names / traversal paths / symlink entries | 0 / 0 / 0 |

No branch, index, ZIP, checksum, source, test, dataset, model, or export operation was performed. The new report is the only file created.

## 2. Dataset-derived content and disposition evidence

### MTG-Jamendo

`reports/multisource/LICENSE_MATRIX.md` (MTG row) and `DATASET_CARD.md` section 3.1 record metadata as CC BY-NC-SA 4.0, requiring attribution, noncommercial use, and ShareAlike; the same documents separately require per-track audio-license checks and prohibit raw-audio redistribution. This is the project's recorded policy, not an independent legal opinion. No external license text was fetched.

The packaged `data/manifests/mtg_jamendo_manifest.json` contains aggregate counts (55,609 metadata tracks, 36,367 usable, 3,565 artists, 95 tags), says audio is unavailable/zero, and has no original track rows or audio. Its notes separately state 36,728 eligible license records and 349 pilot candidates. `outputs/exports/research_provenance.json` identifies MTG-Jamendo and a dataset commit, says audio is blocked/ML is not verified, and records 36,664 eligible licenses. Notebook 01 uses `load_metadata_catalog()`, `get_license_summary_dict()` and `get_split_audit_dict()` and caches aggregate genre/license tables and a chart, not track-level rows.

`data/splits/split_audit.json` contains original track/artist identifier fields and audio-checksum audit results, but no audio bytes. It records 25 cross-split duplicate-hash groups and 62 affected identifiers overall; the genre subset records 25 groups and 60 identifiers. Its split status is `PASS` while the root checksum status warns of cross-split duplicates. Its dataset/license connection is indirect, supported by the MTG research provenance, notebook and report.

**Disposition:** the three MTG-derived entries above, Notebook 01, the six charts, four tables, generic research provenance, dataset-overview report and two final research reports are `HOLD — INSUFFICIENT EVIDENCE`. They are aggregate/metadata-derived rather than raw audio, but neither aggregated form nor a filename establishes redistribution permission. The archive has no per-chart/table/report source-to-license map.

### FMA and MagnaTagATune

- `data/manifests/fma_small_manifest.json` is an aggregate manifest (8,000 metadata tracks, eight genres; audio unavailable/zero), not track rows or audio. `configs/datasets/datasets_registry.yaml` and the license matrix say metadata is CC BY but audio licensing is per-track and commercial use is not cleared. The ZIP does not establish a per-track license basis for this derivative manifest. **Disposition: HOLD.**
- `data/manifests/magnatagatune_manifest.json` is an aggregate manifest (25,863 metadata tracks, 21,642 usable, 188 tags; audio unavailable/zero), not audio or per-track rows. The registry calls it `RESEARCH_ONLY_ATTRIBUTION`; the matrix describes NC-SA terms and excludes Echo Nest-derived material. Neither provides file-level permission for this aggregate manifest. **Disposition: HOLD.**
- The matrix's broader “Audio + CSVs OK” statement for MagnaTagATune is not reconciled with the registry or a file-level license. No FMA or MagnaTagATune audio, Echo Nest dump, MSD content, or OpenMIC content appears in the ZIP.
- `src/data/adapters/*` are source code, not dataset payload; dataset names in adapter paths are not violations.

### Cached outputs, models, and synthetic records

- The six chart PNGs and four `outputs/tables/verified_*.csv` files are aggregate-style outputs. Their source is associated with MTG by the notebook/research context, but no per-file provenance establishes source/licensing. They remain held.
- `outputs/reports/dataset_overview.md` and the final Markdown/HTML reports identify MTG and contain aggregate counts/status claims; they remain held pending source/count reconciliation.
- The other five cached `outputs/reports/` documents state that experiments/audio are blocked or not verified and provide no real-data metrics. The model-evaluation report says no model was trained and no evaluation result exists. They are `INTERNAL_ONLY`, not model evidence.
- The ZIP has no `models/experiments/` entries and no model artifact elsewhere. `docs/MODEL_CARD.md` also states zero trained weights and blocked real-audio training.
- Six CSV exports have matching provenance sidecars identifying synthetic origin: one synthetic 440 Hz feature row and five synthetic demo outputs. The K-means CSV has 144 rows with `track_id`/`artist_id`; every value has a synthetic/demo prefix. These contain no identified original dataset records and are `PUBLIC_RELEASE` with synthetic labels intact.
- Synthetic sidecars also carry an MTG commit in `dataset_version` while `source_dataset` and `data_status` say synthetic. This is ambiguous lineage metadata, not proof the rows came from MTG; clarify the field semantics before relying on it as provenance.
- Notebooks 02–05 branch on `inspect_platform_status()` and choose `load_or_create_synthetic_demo()` when audio is not verified; their markdown warns that outputs are synthetic. They are classified `PUBLIC_RELEASE_WITH_ATTRIBUTION`, retaining those warnings. Notebook 01 is different: its source and cached outputs are MTG-derived.

### Unreconciled claims

The MTG manifest says `track_count_usable=36,367`; its notes say 36,728 eligible-license records; `research_provenance.json` and Notebook 01 say 36,664; the final report uses 36,728. The 55,609 cleaned-tag subset and 55,701 broader metadata figure may refer to different populations, but packaged source files do not reconcile them. The dataset card is dated 2026-11-28 and records metadata not downloaded at that time; a later manifest (2026-12-05) says metadata verified, which may reflect progress but cannot be independently checked from the ZIP. `split_audit.json`'s `PASS` does not mean checksum uniqueness passed.

The notebooks/final report describe 65 features while `PROJECT_SPEC.md` specifies 61. This is not a licensing violation, but is a reliability discrepancy in cached outputs.

## 3. Operational metadata and internal development material

- `data/manifests/audio_channel_probe.json` records `candidate_archive`, `disk_free_bytes`, `disk_free_gib`, `audio_download_status`, and per-channel request/status fields. These are local diagnostic/environment details, not credentials or user identity. `INTERNAL_ONLY`.
- `.github/modernize/canvas-musicscope-phase-2a1.json` contains a `source` workspace-path field, goal/plan/delegate and `steps.*.status`/timestamps. The path value is withheld. Local workflow state, not a secret. `INTERNAL_ONLY`.
- A path-only scan found absolute Windows paths in 36 text entries, with a user-profile component in 3. Values are withheld. These are environment disclosures, not proof of credentials. No archive member name contains a secret/credential/password/token/private-key marker; this filename-level observation is not an exhaustive secret scan, and no credential-looking entry was opened.
- All `reports/**` files are `INTERNAL_ONLY` phase/release/risk/implementation audit material. Several contain internal status and local workspace references. `reports/multisource/RISK_REGISTER.md` describes packaging gaps that conflict with the current script's expanded exclusions, so it is stale as a statement of current controls.
- `BACKUP_DATASET_AUDIT.md`, `BACKUP_DATASET_IMPLEMENTATION_REPORT.md`, planning/acceptance documents, the MTG access request, and the five unverified `outputs/reports/` documents are internal development records, not evidence of dataset payload.
- The archive contains no root `LICENSE` entry. This prevents this audit from certifying a public software redistribution license.

## 4. Per-file classification totals and lists

Appendix A gives the exact archive path, uncompressed size, disposition, and evidence code for every entry.

### Hold pending provenance/license-owner review (19)

`data/manifests/{mtg_jamendo_manifest,magnatagatune_manifest,fma_small_manifest}.json`; `data/splits/split_audit.json`; `notebooks/01_dataset_exploration.ipynb`; `outputs/exports/research_provenance.json`; all six `outputs/charts/*.png`; all four `outputs/tables/verified_*.csv`; `outputs/reports/dataset_overview.md`; `outputs/reports/final_research_report.md`; `outputs/reports/final_research_report.html`.

### Keep internal / exclude from public package as-is (77)

All `reports/**` entries; `.github/modernize/canvas-musicscope-phase-2a1.json`; `data/manifests/audio_channel_probe.json`; the backup audit/implementation, dataset card, project spec, acceptance/plan/access-request/user-guide records; and the five unverified `outputs/reports/` status artifacts. Appendix A lists each one separately.

### Retain with source attribution/citations and notices (12)

`README.md`; `configs/datasets/datasets_registry.yaml`; `docs/ARCHITECTURE.md`; `docs/DATA_DICTIONARY.md`; `docs/MODEL_CARD.md`; `docs/RESEARCH_FAQ.md`; `docs/RESEARCH_METHODOLOGY.md`; `docs/RESEARCH_REPORT_GENERATOR.md`; and notebooks 02–05. Retain the synthetic-only warnings in notebooks 02–05. Attribution refers to source/project context, not a claim that cached demos used real dataset records.

The remaining 165 entries are classified `PUBLIC_RELEASE` for this dataset-content audit only; this does not establish project-code licensing.

## 5. Packaging rules and test behavior

The packaged `scripts/package_release.py` and `tests/unit/test_release_packaging.py` are byte-for-byte equal to the current workspace versions. `should_include()`/`collect_release_files()` exclude selected raw/backup/cache/model trees and media/archive/model suffixes, and screen selected dataset identity tokens. These are path/extension heuristics: they do not inspect licensing, content provenance, embedded identifiers, local paths in documents, or internal-report status. Collection does not use `.gitignore`.

The module has no argument parser; the `__main__` path calls the build routine without interpreting arguments. Thus `--help` is not a help-only mode and would enter the ZIP/checksum write path. This task did not execute the script, `--help`, or packaging tests.

`tests/unit/test_release_packaging.py` checks path inclusion/exclusion and isolated archive construction. It has no assertions for content lineage, license terms, attribution completeness, or synthetic-vs-real cached notebook/report data. Several suffix fixtures are under independently excluded paths, so those assertions do not prove the suffix rule itself excluded them.

## 6. Human / license-owner confirmations required

1. Confirm whether each MTG-derived manifest, split identifier/checksum audit, cached aggregate, and chart/table may be redistributed under the documented CC BY-NC-SA conditions; specify noncommercial scope, attribution, ShareAlike treatment, and whether identifier/hash outputs are permitted.
2. Reconcile the MTG counts against exact source records and artifact-generation runs, and supply per-file provenance without exposing identifiers in a public report.
3. Confirm FMA and MagnaTagATune aggregate-manifest rights; provide source/license provenance and reconcile the MagnaTagATune matrix-versus-registry wording. Do not infer universal FMA track rights.
4. Approve treatment/sanitization of internal reports and local environment/workflow paths. No path values are reproduced here.
5. Clarify the synthetic sidecar `dataset_version` field and the 61-versus-65 feature-count discrepancy.
6. Identify the project software license; none is included at the ZIP root.

## 7. Final verdict

**`INCONCLUSIVE — HOLD`**

Integrity checks pass and no prohibited raw dataset/model payload is confirmed. The 19 held dataset-derived entries lack sufficient artifact-level permission/provenance evidence; internal/local materials are unsuitable for public release as-is; and the archive lacks a root software `LICENSE`. No confirmed violation supports `FAIL`, but the evidence does not support a verified or conditional release. Do not begin Phase 2B based on this disposition.

## 8. Final verification record

Post-report ZIP hash/size/entry/CRC, checksum-file contents, branch, HEAD, `git diff --check`, and `git status --short` are recorded below after the report was written.

| Post-report check | Result |
|---|---|
| ZIP SHA-256 / checksum-file match | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` / MATCH |
| ZIP size / entry count / CRC | 1,500,082 bytes / 273 / PASS (`testzip()` returned no bad entry) |
| ZIP and checksum modification times | Same as initial baseline |
| Branch / HEAD | `phase-8-accuracy-reliability` / `73f7ac27ff444595f909bdb3351f3645da25230a` (unchanged) |
| `git diff --check` | No whitespace errors; Git emitted only existing LF-to-CRLF working-copy warnings |
| `git status --short` | Same pre-existing dirty status as initial capture; the new report is within the already-untracked `reports/multisource/` tree |

## Appendix A — Full per-entry disposition

Evidence codes:

- `E1`: Dataset-specific manifest facts and license evidence in `DATASET_CARD.md`, `configs/datasets/datasets_registry.yaml`, and `reports/multisource/LICENSE_MATRIX.md`; aggregate only, with source-file/permission gaps.
- `E2`: Split-audit identifier/hash fields, status, and indirect MTG source evidence; checksums warn despite split `PASS`.
- `E3`: Notebook 01 source cells and cached MTG aggregate outputs.
- `E4`: Chart/table aggregate without per-file source/license records.
- `E5`: Cached MTG reports with aggregate/status claims and unresolved lineage.
- `E6`: Generic research provenance with no artifact map/license field and conflicting eligible counts.
- `E7`: Internal release/phase/risk audit or report; operational assertions and/or workspace references, values withheld.
- `E8`: Local probe/workflow metadata; field names and risk categories in section 3.
- `E9`: Generated status report stating not verified/audio blocked; internal, not validated model result.
- `E10`: Planning, access-request, or backup-dataset internal documentation.
- `E11`: Environment-specific project spec/user-guide/card details; internal as packaged.
- `A1`: Notebook code/warnings select synthetic fallback when audio is not verified; preserve warnings and source context.
- `A2`: Dataset/project documentation or registry; no raw records, retain citations and applicable notices.
- `P1`: Synthetic CSV or matching provenance sidecar explicitly marks synthetic origin.
- `P2`: Application/source/test/configuration or empty placeholder; not dataset/model payload. Not a software-license grant.

| Archive path | Uncompressed bytes | Disposition | Evidence |
| `.devcontainer/devcontainer.json` | 868 | `PUBLIC_RELEASE` | P2 |
| `.github/modernize/canvas-musicscope-phase-2a1.json` | 614 | `INTERNAL_ONLY` | E8 |
| `.github/workflows/accuracy-regression.yml` | 1,091 | `PUBLIC_RELEASE` | P2 |
| `.gitignore` | 1,007 | `PUBLIC_RELEASE` | P2 |
| `.streamlit/config.toml` | 287 | `PUBLIC_RELEASE` | P2 |
| `ACCEPTANCE_CRITERIA.md` | 10,895 | `INTERNAL_ONLY` | E10 |
| `app/components/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `app/pages/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `app.py` | 4,674 | `PUBLIC_RELEASE` | P2 |
| `BACKUP_DATASET_AUDIT.md` | 10,863 | `INTERNAL_ONLY` | E10 |
| `BACKUP_DATASET_IMPLEMENTATION_REPORT.md` | 11,557 | `INTERNAL_ONLY` | E10 |
| `configs/audio_config.yaml` | 615 | `PUBLIC_RELEASE` | P2 |
| `configs/datasets/datasets_registry.yaml` | 5,119 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `configs/feature_config.yaml` | 2,088 | `PUBLIC_RELEASE` | P2 |
| `configs/model_config.yaml` | 926 | `PUBLIC_RELEASE` | P2 |
| `configs/project_config.yaml` | 3,083 | `PUBLIC_RELEASE` | P2 |
| `dashboard/__init__.py` | 69 | `PUBLIC_RELEASE` | P2 |
| `dashboard/components/__init__.py` | 58 | `PUBLIC_RELEASE` | P2 |
| `dashboard/components/backup_datasets.py` | 19,913 | `PUBLIC_RELEASE` | P2 |
| `dashboard/components/charts.py` | 334 | `PUBLIC_RELEASE` | P2 |
| `dashboard/components/metrics.py` | 783 | `PUBLIC_RELEASE` | P2 |
| `dashboard/components/page_helpers.py` | 1,946 | `PUBLIC_RELEASE` | P2 |
| `dashboard/components/sidebar.py` | 1,988 | `PUBLIC_RELEASE` | P2 |
| `dashboard/components/status.py` | 2,750 | `PUBLIC_RELEASE` | P2 |
| `dashboard/theme.py` | 6,508 | `PUBLIC_RELEASE` | P2 |
| `data/manifests/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `data/manifests/audio_channel_probe.json` | 2,038 | `INTERNAL_ONLY` | E8 |
| `data/manifests/fma_small_manifest.json` | 1,206 | `HOLD ? INSUFFICIENT EVIDENCE` | E1 |
| `data/manifests/magnatagatune_manifest.json` | 1,519 | `HOLD ? INSUFFICIENT EVIDENCE` | E1 |
| `data/manifests/mtg_jamendo_manifest.json` | 1,406 | `HOLD ? INSUFFICIENT EVIDENCE` | E1 |
| `data/processed/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `data/splits/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `data/splits/split_audit.json` | 16,757 | `HOLD ? INSUFFICIENT EVIDENCE` | E2 |
| `DATASET_CARD.md` | 15,158 | `INTERNAL_ONLY` | E11 |
| `docs/ADVANCED_STATISTICS_METHODOLOGY.md` | 3,901 | `PUBLIC_RELEASE` | P2 |
| `docs/ARCHITECTURE.md` | 9,334 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `docs/DATA_DICTIONARY.md` | 7,605 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `docs/DEVELOPER_GUIDE.md` | 3,533 | `PUBLIC_RELEASE` | P2 |
| `docs/LISTENER_DATA_DICTIONARY.md` | 3,375 | `PUBLIC_RELEASE` | P2 |
| `docs/LISTENER_TRENDS_METHODOLOGY.md` | 3,996 | `PUBLIC_RELEASE` | P2 |
| `docs/MODEL_CARD.md` | 2,744 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `docs/MTG_DATASET_ACCESS_REQUEST.md` | 4,429 | `INTERNAL_ONLY` | E10 |
| `docs/MUSIC_SIMILARITY_METHODOLOGY.md` | 3,438 | `PUBLIC_RELEASE` | P2 |
| `docs/PHASE2_PLAN.md` | 7,380 | `INTERNAL_ONLY` | E10 |
| `docs/RESEARCH_FAQ.md` | 22,096 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `docs/RESEARCH_METHODOLOGY.md` | 6,505 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `docs/RESEARCH_REPORT_GENERATOR.md` | 2,847 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `docs/USER_GUIDE.md` | 5,955 | `INTERNAL_ONLY` | E11 |
| `docs/VIETNAMESE_GLOSSARY.md` | 13,002 | `PUBLIC_RELEASE` | P2 |
| `ML_DESIGN.md` | 14,668 | `PUBLIC_RELEASE` | P2 |
| `notebooks/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `notebooks/01_dataset_exploration.ipynb` | 81,332 | `HOLD ? INSUFFICIENT EVIDENCE` | E3 |
| `notebooks/02_audio_feature_analysis.ipynb` | 104,507 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A1 |
| `notebooks/03_statistical_analysis.ipynb` | 92,967 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A1 |
| `notebooks/04_clustering_and_pca.ipynb` | 126,347 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A1 |
| `notebooks/05_genre_classification.ipynb` | 17,185 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A1 |
| `outputs/charts/01_dataset_overview.png` | 92,330 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/charts/02_genre_distribution.png` | 128,560 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/charts/03_artist_distribution.png` | 68,117 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/charts/04_license_distribution.png` | 89,493 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/charts/05_tag_frequency.png` | 137,638 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/charts/06_multilabel_distribution.png` | 83,627 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/exports/ephemeral_audio_features.csv` | 2,222 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/ephemeral_audio_features_provenance.json` | 2,186 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/research_provenance.json` | 582 | `HOLD ? INSUFFICIENT EVIDENCE` | E6 |
| `outputs/exports/synthetic_classification_comparison.csv` | 825 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_classification_comparison_provenance.json` | 1,208 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_correlations_fdr.csv` | 14,738 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_correlations_fdr_provenance.json` | 1,239 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_descriptive_stats.csv` | 1,964 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_descriptive_stats_provenance.json` | 1,249 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_kmeans_assignments.csv` | 11,697 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_kmeans_assignments_provenance.json` | 1,091 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_per_label_evaluation.csv` | 500 | `PUBLIC_RELEASE` | P1 |
| `outputs/exports/synthetic_per_label_evaluation_provenance.json` | 1,160 | `PUBLIC_RELEASE` | P1 |
| `outputs/reports/clustering_report.md` | 830 | `INTERNAL_ONLY` | E9 |
| `outputs/reports/dataset_overview.md` | 1,035 | `HOLD ? INSUFFICIENT EVIDENCE` | E5 |
| `outputs/reports/exploratory_analysis.md` | 981 | `INTERNAL_ONLY` | E9 |
| `outputs/reports/final_research_report.html` | 6,797 | `HOLD ? INSUFFICIENT EVIDENCE` | E5 |
| `outputs/reports/final_research_report.md` | 6,181 | `HOLD ? INSUFFICIENT EVIDENCE` | E5 |
| `outputs/reports/model_evaluation_report.md` | 795 | `INTERNAL_ONLY` | E9 |
| `outputs/reports/pca_report.md` | 780 | `INTERNAL_ONLY` | E9 |
| `outputs/reports/statistical_analysis.md` | 977 | `INTERNAL_ONLY` | E9 |
| `outputs/tables/verified_license_distribution.csv` | 135 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/tables/verified_top_genres.csv` | 242 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/tables/verified_top_instruments.csv` | 251 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `outputs/tables/verified_top_moodthemes.csv` | 222 | `HOLD ? INSUFFICIENT EVIDENCE` | E4 |
| `packages.txt` | 19 | `PUBLIC_RELEASE` | P2 |
| `pages/01_Overview.py` | 5,962 | `PUBLIC_RELEASE` | P2 |
| `pages/02_Dataset_Explorer.py` | 9,346 | `PUBLIC_RELEASE` | P2 |
| `pages/03_Audio_Features.py` | 2,750 | `PUBLIC_RELEASE` | P2 |
| `pages/04_Statistical_Analysis.py` | 11,420 | `PUBLIC_RELEASE` | P2 |
| `pages/05_Correlation_Analysis.py` | 6,082 | `PUBLIC_RELEASE` | P2 |
| `pages/06_KMeans_Clustering.py` | 7,371 | `PUBLIC_RELEASE` | P2 |
| `pages/07_PCA_Analysis.py` | 6,352 | `PUBLIC_RELEASE` | P2 |
| `pages/08_Genre_Classification.py` | 6,801 | `PUBLIC_RELEASE` | P2 |
| `pages/09_Model_Evaluation.py` | 8,054 | `PUBLIC_RELEASE` | P2 |
| `pages/10_Audio_Analyzer.py` | 5,309 | `PUBLIC_RELEASE` | P2 |
| `pages/11_Research_FAQ.py` | 20,630 | `PUBLIC_RELEASE` | P2 |
| `pages/12_Listener_Trends.py` | 21,256 | `PUBLIC_RELEASE` | P2 |
| `pages/13_Music_Similarity.py` | 7,538 | `PUBLIC_RELEASE` | P2 |
| `pages/14_Research_Reports.py` | 6,595 | `PUBLIC_RELEASE` | P2 |
| `PROJECT_SPEC.md` | 13,523 | `INTERNAL_ONLY` | E11 |
| `pyproject.toml` | 1,108 | `PUBLIC_RELEASE` | P2 |
| `README.md` | 12,889 | `PUBLIC_RELEASE_WITH_ATTRIBUTION` | A2 |
| `reports/archive_readiness_audit.json` | 1,041 | `INTERNAL_ONLY` | E7 |
| `reports/audio_validation.md` | 3,200 | `INTERNAL_ONLY` | E7 |
| `reports/figures/.gitkeep` | 0 | `INTERNAL_ONLY` | E7 |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.json` | 5,173 | `INTERNAL_ONLY` | E7 |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.md` | 6,802 | `INTERNAL_ONLY` | E7 |
| `reports/FINAL_STAGED_RELEASE_AUDIT.json` | 5,368 | `INTERNAL_ONLY` | E7 |
| `reports/FINAL_STAGED_RELEASE_AUDIT.md` | 7,569 | `INTERNAL_ONLY` | E7 |
| `reports/FINAL_VIETNAMESE_RELEASE_READINESS.md` | 9,445 | `INTERNAL_ONLY` | E7 |
| `reports/GITHUB_RELEASE_READINESS.json` | 2,055 | `INTERNAL_ONLY` | E7 |
| `reports/GITHUB_RELEASE_READINESS.md` | 1,900 | `INTERNAL_ONLY` | E7 |
| `reports/license_audit.md` | 3,232 | `INTERNAL_ONLY` | E7 |
| `reports/MASTER_IMPLEMENTATION_BASELINE.md` | 3,839 | `INTERNAL_ONLY` | E7 |
| `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md` | 3,323 | `INTERNAL_ONLY` | E7 |
| `reports/metadata_audit.md` | 7,393 | `INTERNAL_ONLY` | E7 |
| `reports/metrics/.gitkeep` | 0 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/ARCHITECTURE_PROPOSAL.md` | 20,888 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/IMPLEMENTATION_ROADMAP.md` | 8,765 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/LICENSE_MATRIX.md` | 10,396 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/phase-2a/PHASE_2A1_ENVIRONMENT_DIAGNOSTIC.md` | 11,155 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md` | 10,852 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md` | 23,162 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/PHASE_0_AUDIT.md` | 29,458 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/PHASE_2A_BASELINE.md` | 5,963 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/PHASE_2A_EXECUTION_REPORT.md` | 12,422 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/RISK_REGISTER.md` | 11,895 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md` | 25,556 | `INTERNAL_ONLY` | E7 |
| `reports/multisource/STORAGE_ESTIMATES.md` | 11,581 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE2_1_FINAL_REPORT.md` | 8,639 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE2_2_FINAL_REPORT.md` | 14,439 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE2_FINAL_REPORT.md` | 16,535 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json` | 4,004 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md` | 12,321 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.json` | 6,654 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.md` | 7,929 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE5_VISUAL_QA_AUDIT.json` | 5,938 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE5_VISUAL_QA_AUDIT.md` | 13,566 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.json` | 3,703 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.md` | 6,776 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.json` | 3,769 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md` | 11,731 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.json` | 8,212 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.md` | 9,789 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.json` | 22,303 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.md` | 14,725 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.json` | 7,416 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.md` | 14,343 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.json` | 13,008 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.md` | 13,785 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.json` | 9,182 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.md` | 14,484 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.json` | 7,877 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md` | 12,549 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json` | 6,844 | `INTERNAL_ONLY` | E7 |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md` | 22,108 | `INTERNAL_ONLY` | E7 |
| `reports/pilot_integrity_audit.md` | 1,290 | `INTERNAL_ONLY` | E7 |
| `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json` | 3,867 | `INTERNAL_ONLY` | E7 |
| `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md` | 9,144 | `INTERNAL_ONLY` | E7 |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.json` | 4,206 | `INTERNAL_ONLY` | E7 |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.md` | 2,681 | `INTERNAL_ONLY` | E7 |
| `reports/VIETNAMIZATION_AUDIT.json` | 2,822 | `INTERNAL_ONLY` | E7 |
| `reports/VIETNAMIZATION_AUDIT.md` | 6,385 | `INTERNAL_ONLY` | E7 |
| `requirements-lock.txt` | 1,913 | `PUBLIC_RELEASE` | P2 |
| `requirements.txt` | 480 | `PUBLIC_RELEASE` | P2 |
| `RESEARCH_PLAN.md` | 10,820 | `INTERNAL_ONLY` | E10 |
| `scripts/build_notebooks.py` | 19,301 | `PUBLIC_RELEASE` | P2 |
| `scripts/package_release.py` | 9,503 | `PUBLIC_RELEASE` | P2 |
| `src/__init__.py` | 34 | `PUBLIC_RELEASE` | P2 |
| `src/audio/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/audio/__init__.py` | 62 | `PUBLIC_RELEASE` | P2 |
| `src/audio/validator.py` | 6,545 | `PUBLIC_RELEASE` | P2 |
| `src/classification/__init__.py` | 986 | `PUBLIC_RELEASE` | P2 |
| `src/classification/benchmark.py` | 25,440 | `PUBLIC_RELEASE` | P2 |
| `src/classification/multilabel.py` | 13,442 | `PUBLIC_RELEASE` | P2 |
| `src/clustering/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/clustering/__init__.py` | 47 | `PUBLIC_RELEASE` | P2 |
| `src/clustering/kmeans_pipeline.py` | 4,472 | `PUBLIC_RELEASE` | P2 |
| `src/config.py` | 5,603 | `PUBLIC_RELEASE` | P2 |
| `src/data/__init__.py` | 78 | `PUBLIC_RELEASE` | P2 |
| `src/data/adapters/__init__.py` | 1,194 | `PUBLIC_RELEASE` | P2 |
| `src/data/adapters/base_adapter.py` | 14,164 | `PUBLIC_RELEASE` | P2 |
| `src/data/adapters/dataset_registry.py` | 3,490 | `PUBLIC_RELEASE` | P2 |
| `src/data/adapters/fma_adapter.py` | 11,176 | `PUBLIC_RELEASE` | P2 |
| `src/data/adapters/gtzan_adapter.py` | 12,504 | `PUBLIC_RELEASE` | P2 |
| `src/data/adapters/magnatagatune_adapter.py` | 13,035 | `PUBLIC_RELEASE` | P2 |
| `src/data/adapters/mtg_adapter.py` | 6,584 | `PUBLIC_RELEASE` | P2 |
| `src/dimensionality/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/dimensionality_reduction/__init__.py` | 44 | `PUBLIC_RELEASE` | P2 |
| `src/dimensionality_reduction/pca_pipeline.py` | 3,953 | `PUBLIC_RELEASE` | P2 |
| `src/eda/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/evaluation/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/evaluation/__init__.py` | 63 | `PUBLIC_RELEASE` | P2 |
| `src/evaluation/metrics.py` | 9,456 | `PUBLIC_RELEASE` | P2 |
| `src/feature_extraction/__init__.py` | 1,012 | `PUBLIC_RELEASE` | P2 |
| `src/feature_extraction/extractor.py` | 10,454 | `PUBLIC_RELEASE` | P2 |
| `src/feature_extraction/pipeline.py` | 15,010 | `PUBLIC_RELEASE` | P2 |
| `src/features/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/i18n/__init__.py` | 588 | `PUBLIC_RELEASE` | P2 |
| `src/i18n/vi.py` | 19,580 | `PUBLIC_RELEASE` | P2 |
| `src/ingestion/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/ingestion/__init__.py` | 48 | `PUBLIC_RELEASE` | P2 |
| `src/ingestion/archive_pilot.py` | 19,149 | `PUBLIC_RELEASE` | P2 |
| `src/ingestion/channels.py` | 3,930 | `PUBLIC_RELEASE` | P2 |
| `src/ingestion/licenses.py` | 13,644 | `PUBLIC_RELEASE` | P2 |
| `src/ingestion/metadata.py` | 14,084 | `PUBLIC_RELEASE` | P2 |
| `src/ingestion/pilot.py` | 4,850 | `PUBLIC_RELEASE` | P2 |
| `src/listener_analytics/__init__.py` | 1,295 | `PUBLIC_RELEASE` | P2 |
| `src/listener_analytics/analytics.py` | 30,718 | `PUBLIC_RELEASE` | P2 |
| `src/listener_analytics/privacy.py` | 5,035 | `PUBLIC_RELEASE` | P2 |
| `src/listener_analytics/schemas.py` | 9,516 | `PUBLIC_RELEASE` | P2 |
| `src/modeling/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/preprocessing/__init__.py` | 91 | `PUBLIC_RELEASE` | P2 |
| `src/preprocessing/dataset_builder.py` | 20,326 | `PUBLIC_RELEASE` | P2 |
| `src/reporting/__init__.py` | 96 | `PUBLIC_RELEASE` | P2 |
| `src/reporting/generator.py` | 18,393 | `PUBLIC_RELEASE` | P2 |
| `src/services/__init__.py` | 78 | `PUBLIC_RELEASE` | P2 |
| `src/services/advanced_statistics.py` | 42,261 | `PUBLIC_RELEASE` | P2 |
| `src/services/analytics_service.py` | 8,851 | `PUBLIC_RELEASE` | P2 |
| `src/services/backup_dataset_service.py` | 2,841 | `PUBLIC_RELEASE` | P2 |
| `src/services/music_similarity.py` | 17,106 | `PUBLIC_RELEASE` | P2 |
| `src/services/research_faq_content.py` | 51,206 | `PUBLIC_RELEASE` | P2 |
| `src/services/research_report_generator.py` | 36,734 | `PUBLIC_RELEASE` | P2 |
| `src/statistical_analysis/__init__.py` | 70 | `PUBLIC_RELEASE` | P2 |
| `src/statistical_analysis/correlation.py` | 3,026 | `PUBLIC_RELEASE` | P2 |
| `src/statistical_analysis/stats.py` | 4,639 | `PUBLIC_RELEASE` | P2 |
| `src/validation/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/validation/__init__.py` | 72 | `PUBLIC_RELEASE` | P2 |
| `src/validation/splits.py` | 6,001 | `PUBLIC_RELEASE` | P2 |
| `src/visualization/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `src/visualization/__init__.py` | 82 | `PUBLIC_RELEASE` | P2 |
| `src/visualization/listener_charts.py` | 8,570 | `PUBLIC_RELEASE` | P2 |
| `src/visualization/plotly_charts.py` | 13,593 | `PUBLIC_RELEASE` | P2 |
| `src/visualization/similarity_charts.py` | 4,541 | `PUBLIC_RELEASE` | P2 |
| `src/visualization/static_charts.py` | 9,991 | `PUBLIC_RELEASE` | P2 |
| `tests/conftest.py` | 215 | `PUBLIC_RELEASE` | P2 |
| `tests/dashboard/test_streamlit_smoke.py` | 4,102 | `PUBLIC_RELEASE` | P2 |
| `tests/integration/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `tests/integration/test_backup_datasets_e2e.py` | 4,676 | `PUBLIC_RELEASE` | P2 |
| `tests/integration/test_end_to_end_pipeline.py` | 3,574 | `PUBLIC_RELEASE` | P2 |
| `tests/leakage/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `tests/leakage/test_split_leakage.py` | 17,037 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/.gitkeep` | 0 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_advanced_statistics.py` | 5,508 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_archive_pilot.py` | 12,609 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_audio_manifest.py` | 3,408 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_audio_validation.py` | 2,593 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_cloud_deployment_readiness.py` | 5,650 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_dataset_adapters.py` | 7,080 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_feature_cache_and_mel.py` | 3,683 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_feature_extraction.py` | 3,446 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_license_parser.py` | 4,232 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_listener_trends.py` | 10,678 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_localization_vi.py` | 3,625 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_metadata_parser.py` | 2,243 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_ml_benchmark_and_single_label.py` | 11,932 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_model_accuracy.py` | 2,147 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_music_similarity.py` | 10,678 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_notebooks.py` | 1,498 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_release_packaging.py` | 7,777 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_reporting_and_exports.py` | 3,090 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_research_faq.py` | 7,902 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_research_report_generator.py` | 2,397 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_stats_clustering_pca.py` | 4,135 | `PUBLIC_RELEASE` | P2 |
| `tests/unit/test_track_uniqueness.py` | 1,173 | `PUBLIC_RELEASE` | P2 |
| `tests/validation/test_pdf_regression_phase8_1.py` | 2,923 | `PUBLIC_RELEASE` | P2 |
| `tests/validation/test_platform_security_phase8_3.py` | 5,350 | `PUBLIC_RELEASE` | P2 |
| `tests/validation/test_similarity_and_analytics_validation.py` | 9,148 | `PUBLIC_RELEASE` | P2 |
| `tests/validation/test_statistical_edge_cases_phase8_1.py` | 7,612 | `PUBLIC_RELEASE` | P2 |
| `tests/validation/test_statistical_independent_validation.py` | 15,757 | `PUBLIC_RELEASE` | P2 |

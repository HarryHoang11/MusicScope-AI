# PHASE 2A.1 — READ-ONLY RELEASE FORENSIC AUDIT

**Audit date:** 2026-12-12  
**Repository:** `D:\CSA\MusicScope AI`  
**Branch / HEAD:** `phase-8-accuracy-reliability` / `73f7ac27ff444595f909bdb3351f3645da25230a`  
**Target:** `dist/MusicScope_AI_Complete.zip` and `dist/MusicScope_AI_SHA256.txt`  
**Verdict:** `INCONCLUSIVE`

## Executive Summary

The existing ZIP has a valid CRC, no duplicate entry names, no absolute/traversal entry paths, and no symlink entries. Its SHA-256 matches the current checksum file. This proves archive integrity, not permission to redistribute its contents.

No raw audio, dataset archive, `data/backup` or `data/raw` payload, model artifact, OpenMIC/MSD payload, or named credential/secrets file was found in the ZIP. However, the ZIP contains MTG-derived metadata summaries and split-audit identifiers, a notebook with cached MTG aggregates, internal release/audit reports, local environment diagnostics, and a Modernization Workflow state containing local workspace information. Those entries need publication-scope, attribution, and provenance review. There is no confirmed prohibited audio/model payload, but the available evidence is insufficient to certify every research-derived output for redistribution.

This audit did not execute `scripts/package_release.py`, create a ZIP, change the checksum, extract entries, install packages, or modify source, tests, datasets, models, or exports. ZIP inspection used `zipfile` read-only in memory. Potentially sensitive content values and local account path values are not reproduced here.

## 1. Environment and Git Integrity

Initial audit state:

- Branch: `phase-8-accuracy-reliability`
- HEAD: `73f7ac27ff444595f909bdb3351f3645da25230a`
- `git status --short` showed pre-existing changes, including `M dist/MusicScope_AI_SHA256.txt`, other Phase 2A files, modified provenance exports, and untracked reports/workflow artifacts.
- The checksum file was already modified before this audit. Its committed value is `5ebe7fde8903df4b1f7a99d89a96f184a0a05835874821834801f476dcca87fc`; its current value matches the ZIP digest below.
- The ZIP and checksum file both had a last-write time of 2026-12-12 15:14, before this audit.
- No branch/worktree operation was performed. No PR #5 worktree or Terra AI was accessed.

The audit did not intentionally modify either release artifact or any pre-existing file. This report is the requested new audit deliverable; all other observed dirty state predates it.

## 2. ZIP Integrity and Baseline

| Check | Result |
|---|---:|
| ZIP file size | 1,500,082 bytes |
| SHA-256 of ZIP | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` |
| SHA-256 recorded in checksum file | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` |
| ZIP entries | 273 |
| Sum of uncompressed entry sizes | 2,801,128 bytes |
| Sum of compressed entry sizes | 1,460,582 bytes |
| `ZipFile.testzip()` | PASS (returned no bad entry) |
| Duplicate entry names | 0 |
| Absolute or `..` traversal entry names | 0 |
| Symlink entries | 0 |

The current digest is different from the committed checksum-file value, but matches the currently modified checksum file. The checksum file modification was present at audit start; this audit did not cause it. No pre-audit ZIP digest was recorded in the supplied baseline, so this report does not claim when or by whom the ZIP changed.

## 3. Package Script Analysis

The complete current `scripts/package_release.py` was read; it was not run.

### Extension and archive rules

`EXCLUDED_EXTENSIONS` includes Python bytecode/log/temp extensions; common audio formats (`.mp3`, `.wav`, `.flac`, `.ogg`, `.aiff`, `.aac`, `.m4a`); archive formats (`.tar`, `.gz`, `.tgz`, `.bz2`, `.xz`, `.zip`, `.7z`, `.rar`); and model/data formats (`.parquet`, `.npz`, `.npy`, `.joblib`, `.pkl`, `.pickle`, `.pt`, `.pth`, `.ckpt`, `.h5`, `.hdf5`, `.tfrecord`, `.db`, `.sqlite`).

`MULTIPART_ARCHIVE_RE` covers `.zNN`, `.zip.NNN`, `.tar.gz`, `.tar.bz2`, `.tar.xz`, and three-digit split suffixes. `.tar.gz` is also excluded by its final `.gz` suffix. The current implementation does not exclude every possible media or archive format (for example, `.au`, `.wma`, `.opus`, and other unlisted types); the explicit raw data-directory exclusions provide another layer for `data/raw`.

### Collection and normalization

- `should_include()` resolves paths, rejects paths outside the resolved root, rejects symlinks, then uses POSIX relative paths and lowercase comparisons.
- Top-level exclusions are exact first-component matches; excluded directory names are an explicit set, not a blanket “all hidden directories” rule.
- `.github` and `.streamlit` are therefore included. `.streamlit/secrets.toml` is specifically excluded by relative path.
- `data/raw`, `data/interim`, `data/backup`, `data/processed/cache`, and model artifact/experiment prefixes are excluded case-insensitively.
- Dataset-token filtering is scoped to selected data/model/asset top-level trees. It excludes OpenMIC, MSD/Million Song/Echo Nest, and GTZAN dataset-named assets. This does not block ordinary source code such as `src/data/adapters/gtzan_adapter.py`.
- Generated CSV files under `data/manifests/` are excluded; JSON manifests are allowed except those carrying a blocked dataset identity.
- `collect_release_files()` recursively collects files from the repository filesystem; it does not consult Git tracking status or `.gitignore`. Thus ignored/untracked files can enter the package when they do not match an explicit exclusion.
- Current ZIP path matching is case-insensitive for the tested ASCII names. The ZIP itself has no symlink entry and no path traversal entry.

### Build behavior and `--help`

The module does not define an argument parser. Its `__main__` block calls `build_release_zip()` without inspecting `sys.argv`; consequently `--help` is not a help-only mode and would run the default, destructive packaging path. The default path writes a temporary ZIP, removes/replaces the existing ZIP, and writes the checksum. The audit did not invoke it.

The ZIP passed the script's current path/extension heuristic scan by manual inventory review, but those heuristics do not validate license terms, provenance, internal-report suitability, or secrets generally.

## 4. Dataset/Path Scope Findings

| Archive path scope | Entries | Finding |
|---|---:|---|
| `data/backup/` | 0 | No backup payload included. |
| `data/raw/` | 0 | No raw metadata/audio subtree included. |
| `data/processed/` | 1 | Only empty `.gitkeep`. |
| `data/manifests/` | 5 | Empty placeholder, one local audio-channel/environment probe, and three aggregate FMA/MagnaTagATune/MTG JSON manifests. No raw track table/audio archive. |
| `data/splits/` | 2 | Empty placeholder and a split audit containing split counts plus sampled artist/track overlap identifiers. |
| `models/experiments/` | 0 | No experiment/model artifacts. No model files or model binaries were found elsewhere in the inventory. |
| `outputs/exports/` | 13 | Six CSV exports and seven provenance JSONs. Ephemeral feature export explicitly identifies a synthetic 440 Hz test signal; synthetic exports are labeled as synthetic. The research provenance JSON identifies MTG-Jamendo metadata and blocked audio. |
| `outputs/reports/` | 8 | Cached analysis reports, some naming MTG-Jamendo, without a complete per-file input/provenance record. |
| `.github/modernize/` | 1 | Modernization state JSON includes a local workspace path and workflow goal/status; not application release content. |
| `dist/` | 0 | Neither ZIP nor checksum is nested inside the ZIP. |

No `.tar`, `.tar.gz`, `.zip`, `.zip.001`, `.z01`, `.7z`, `.rar`, `.h5`, `.npz`, `.parquet`, or `.joblib` payload is present in the existing archive. No raw audio extension was found. Dataset names appearing in source code/documentation are not themselves dataset payload.

## 5. Dataset and License Classification

Policy sources reviewed: `reports/multisource/LICENSE_MATRIX.md`, `DATASET_CARD.md`, `PROJECT_SPEC.md`, `reports/multisource/RISK_REGISTER.md`, `docs/MODEL_CARD.md`, and `configs/datasets/datasets_registry.yaml`.

| Dataset/content | Classification | Evidence and release condition |
|---|---|---|
| MTG-Jamendo metadata-derived manifests, split audit, notebook 01 tables/charts, aggregate charts/tables, research provenance | `RESEARCH_ONLY` | Metadata is documented as CC BY-NC-SA 4.0; include attribution, preserve ShareAlike, and keep distribution noncommercial. Split audit contains sampled track/artist overlap identifiers and checksum audit metadata. Notebook 01 cached output includes genre and license-distribution aggregates. |
| FMA summary manifest | `RESEARCH_ONLY` | Manifest reports metadata counts and zero local audio. FMA metadata is CC BY, but audio rights are per-track and the registry has not certified all tracks for release. Attribution remains required. |
| MagnaTagATune summary manifest | `RESEARCH_ONLY` | Summary reports metadata counts and zero local audio. Registry/matrix classifies use as academic research with NC-SA constraints and excludes Echo Nest-derived material. |
| GTZAN | `RESEARCH_ONLY` / `BLOCK` for dataset payload | No GTZAN audio, dataset manifest, feature cache, or model artifact appears in the ZIP. `gtzan_adapter.py` is source code only and is an intentional false positive if classified by filename. GTZAN remains an unlicensed academic benchmark under the supplied policy. |
| MSD / OpenMIC | `BLOCK` for dataset payload | No MSD or OpenMIC dataset payload, manifest, or artifact appears in the ZIP. Mentions in documentation, if any, are policy discussion, not dataset files. |
| Ephemeral/synthetic exports and notebooks 02–05 | `ALLOW` | Provenance identifies a synthetic 440 Hz test signal or synthetic demonstration. Notebook analysis code uses the synthetic demo path; no processed real-audio Parquet is included. |
| Environment probe and Modernization Workflow JSON | `REQUIRES_REVIEW` | They contain local environment/workspace status and path information. No credentials were identified, but these operational artifacts are not needed in a public release. |
| Cached `outputs/reports/*` | `REQUIRES_REVIEW` | These are report outputs rather than source data, but the archive does not establish a complete, per-report source/provenance/license trail. Do not infer redistributability from the report format or filename. |
| Source, tests, app/config/docs | `ALLOW` or `ALLOW_WITH_ATTRIBUTION` | Code/documentation are not dataset payload. Dataset-specific policy documentation should retain its citations and license attribution. |

The manifest files report zero local audio files for MTG, FMA, and MagnaTagATune. The archive contains no model artifact whose provenance must be evaluated.

## 6. Confirmed Violations and Potential Issues

### Confirmed prohibited payload

**None found.** Specifically, the forensic inventory did not find raw audio, dataset archives, backup/raw dataset folders, model weights, GTZAN payload, MSD payload, OpenMIC payload, or Echo Nest feature dumps.

### Potential issues requiring review

1. **MTG-derived metadata distribution conditions:** split audit, aggregate charts/tables, and notebook 01 outputs are derived from MTG metadata. Retain the CC BY-NC-SA attribution/share-alike and noncommercial conditions. The included license matrix and dataset card document the terms, but publication owners should verify that those notices satisfy the intended distribution.
2. **Per-file provenance:** the eight cached output reports lack complete per-file provenance in the archive. Some explicitly reference MTG-Jamendo; others do not identify their source in a machine-verifiable way.
3. **Local operational data:** `data/manifests/audio_channel_probe.json`, `.github/modernize/canvas-musicscope-phase-2a1.json`, and the environment diagnostic report disclose local environment/workspace information. The path values are intentionally not repeated here. These are not credential findings, but should be removed from a public package or separately sanitized after review.
4. **Internal audit material:** numerous release-readiness, phase, and risk reports are bundled. They include internal status and unverified or historical assertions. In particular, the bundled `reports/multisource/RISK_REGISTER.md` describes older packaging gaps that the current `package_release.py` has since addressed; it is stale and could misrepresent current controls.
5. **No blanket secrets guarantee:** no secret-named file was present, and in-memory scans found no matches for private-key headers, common GitHub/AWS token shapes, or common secret-assignment patterns. This limited pattern scan is not an exhaustive secret-detection guarantee. `.env` and generic credential filenames are not comprehensively excluded by the current package rules.

## 7. False Positives

- `src/data/adapters/gtzan_adapter.py`, `fma_adapter.py`, `magnatagatune_adapter.py`, and `mtg_adapter.py` are application source code, not dataset files.
- Test fixtures mention forbidden dataset paths and fake secret-shaped values to verify packaging behavior; they do not contain actual dataset/audio payload or credentials.
- `outputs/exports/ephemeral_audio_features.csv` is explicitly attributed by its provenance record to a synthetic 440 Hz test signal, not to an uploaded real track.
- Dataset names in policy documents are references, not data payload.

## 8. Packaging Test Coverage Review

`tests/unit/test_release_packaging.py` covers:

- Included source/docs/config/license files and a GTZAN adapter false-positive case.
- Outside-root rejection.
- `data/backup/`, cache, model-experiment, OpenMIC/MSD/GTZAN dataset-path exclusion.
- Case-insensitive dataset path matching.
- `.zip`, `.z01`, `.parquet`, `.npz`, `.joblib`, `.h5`, `.tar.gz`, and `.zip.001`-named fixtures.
- Generated manifest CSV and raw metadata paths.
- A dry-run file set and an isolated temporary archive whose entries are checked against the collected paths and for leading traversal/absolute forms.

Coverage gaps and caveats:

- No `.7z` or `.rar` fixture; no standalone `.tar` fixture.
- Several apparent extension cases are placed under an independently excluded path (for example `.tar.gz` under backup, `.zip.001` under backup, `.h5` under MSD, `.npz` under cache, `.joblib` under model experiments). Those assertions do not prove the extension rule itself caused exclusion. `.zip`, `.z01`, and a `.parquet` case do exercise ordinary paths.
- No symlink test, due the prior Windows symlink creation limitation.
- No actual malicious archive-entry traversal fixture; the test checks generated names and outside-root inputs.
- No test for `.env`, generic credentials filenames, or broad hidden directories.
- No content/provenance/license inspection tests. Tests assert paths and file sets, not rights, source identity, or whether cached notebook/report data is real versus synthetic.
- The current test includes a temporary `dry_run=False` archive build in its own `tmp_path`; this audit did not run that test.
- No `--help` behavior test.

## 9. Recommended Remediation (Not Executed)

1. Keep the existing archive/checksum untouched pending the release owner's decision.
2. Before redistributing, remove or sanitize the local environment probe, workflow-state file, and environment diagnostic report from the release selection.
3. Decide whether research-derived MTG metadata aggregates and split identifiers are in scope for the intended noncommercial release; retain explicit CC BY-NC-SA attribution and ShareAlike notices if so.
4. Rebuild provenance for cached `outputs/reports/*` and notebooks, or omit entries whose source/license status cannot be established.
5. Refresh or remove the stale risk register statements after a separate authorized review.
6. Make the packaging CLI help-only behavior explicit in a future code change; `--help` currently does not prevent ZIP creation.
7. Expand tests for independent archive-extension cases, symlinks where supported, generic credential files, and provenance/licensing checks. Do not use the test suite as a substitute for legal review.

No remediation was performed in this audit.

## 10. Final Verdict

**`INCONCLUSIVE`**

Integrity checks pass, and no prohibited raw dataset/audio/model payload was confirmed. However, the archive includes MTG-derived records/aggregates subject to noncommercial attribution/share-alike terms, local operational state, and cached analytical outputs with incomplete per-file provenance. A legally qualified publication owner must resolve those conditions before release. CRC/SHA validity alone is not distribution authorization.

## Appendix A — Full Archive Inventory

Each row records the entry path, uncompressed size (`U`), compressed size (`C`), suffix, dataset identity, classification, and reason code.

Reason codes:

- `A0`: Application code/configuration or general project documentation; no dataset payload identified.
- `A1`: Dataset/policy documentation; retain required attribution/citations.
- `A2`: Explicit synthetic/demo artifact.
- `R1`: Dataset-derived metadata/aggregate under research or attribution license conditions.
- `R2`: Local operational/workflow metadata; review before sharing.
- `R3`: Internal/generated report with incomplete publication provenance or status context.

| Archive path | U (B) | C (B) | Suffix | Dataset identity | Class / reason |
|---|---:|---:|---|---|---|
| `.devcontainer/devcontainer.json` | 868 | 456 | `.json` | none | ALLOW / A0 |
| `.github/modernize/canvas-musicscope-phase-2a1.json` | 614 | 297 | `.json` | local workflow | REQUIRES_REVIEW / R2 |
| `.github/workflows/accuracy-regression.yml` | 1,091 | 490 | `.yml` | none | ALLOW / A0 |
| `.gitignore` | 1,007 | 497 | none | none | ALLOW / A0 |
| `.streamlit/config.toml` | 287 | 202 | `.toml` | none | ALLOW / A0 |
| `ACCEPTANCE_CRITERIA.md` | 10,895 | 4,821 | `.md` | none | ALLOW / A0 |
| `app/components/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `app/pages/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `app.py` | 4,674 | 2,338 | `.py` | none | ALLOW / A0 |
| `BACKUP_DATASET_AUDIT.md` | 10,863 | 5,218 | `.md` | multi-source audit | REQUIRES_REVIEW / R3 |
| `BACKUP_DATASET_IMPLEMENTATION_REPORT.md` | 11,557 | 5,451 | `.md` | multi-source audit | REQUIRES_REVIEW / R3 |
| `configs/audio_config.yaml` | 615 | 356 | `.yaml` | none | ALLOW / A0 |
| `configs/datasets/datasets_registry.yaml` | 5,119 | 2,045 | `.yaml` | multi-source | ALLOW_WITH_ATTRIBUTION / A1 |
| `configs/feature_config.yaml` | 2,088 | 581 | `.yaml` | none | ALLOW / A0 |
| `configs/model_config.yaml` | 926 | 500 | `.yaml` | none | ALLOW / A0 |
| `configs/project_config.yaml` | 3,083 | 1,427 | `.yaml` | none | ALLOW / A0 |
| `dashboard/__init__.py` | 69 | 70 | `.py` | none | ALLOW / A0 |
| `dashboard/components/__init__.py` | 58 | 60 | `.py` | none | ALLOW / A0 |
| `dashboard/components/backup_datasets.py` | 19,913 | 6,635 | `.py` | none | ALLOW / A0 |
| `dashboard/components/charts.py` | 334 | 218 | `.py` | none | ALLOW / A0 |
| `dashboard/components/metrics.py` | 783 | 358 | `.py` | none | ALLOW / A0 |
| `dashboard/components/page_helpers.py` | 1,946 | 892 | `.py` | none | ALLOW / A0 |
| `dashboard/components/sidebar.py` | 1,988 | 939 | `.py` | none | ALLOW / A0 |
| `dashboard/components/status.py` | 2,750 | 1,052 | `.py` | none | ALLOW / A0 |
| `dashboard/theme.py` | 6,508 | 1,588 | `.py` | none | ALLOW / A0 |
| `data/manifests/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `data/manifests/audio_channel_probe.json` | 2,038 | 616 | `.json` | local environment | REQUIRES_REVIEW / R2 |
| `data/manifests/fma_small_manifest.json` | 1,206 | 590 | `.json` | FMA | RESEARCH_ONLY / R1 |
| `data/manifests/magnatagatune_manifest.json` | 1,519 | 731 | `.json` | MagnaTagATune | RESEARCH_ONLY / R1 |
| `data/manifests/mtg_jamendo_manifest.json` | 1,406 | 702 | `.json` | MTG-Jamendo | RESEARCH_ONLY / R1 |
| `data/processed/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `data/splits/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `data/splits/split_audit.json` | 16,757 | 1,516 | `.json` | MTG-Jamendo | RESEARCH_ONLY / R1 |
| `DATASET_CARD.md` | 15,158 | 6,461 | `.md` | multi-source | ALLOW_WITH_ATTRIBUTION / A1 |
| `docs/ADVANCED_STATISTICS_METHODOLOGY.md` | 3,901 | 2,058 | `.md` | none | ALLOW / A0 |
| `docs/ARCHITECTURE.md` | 9,334 | 3,951 | `.md` | none | ALLOW / A0 |
| `docs/DATA_DICTIONARY.md` | 7,605 | 3,407 | `.md` | none | ALLOW / A0 |
| `docs/DEVELOPER_GUIDE.md` | 3,533 | 2,006 | `.md` | none | ALLOW / A0 |
| `docs/LISTENER_DATA_DICTIONARY.md` | 3,375 | 1,694 | `.md` | none | ALLOW / A0 |
| `docs/LISTENER_TRENDS_METHODOLOGY.md` | 3,996 | 2,187 | `.md` | none | ALLOW / A0 |
| `docs/MODEL_CARD.md` | 2,744 | 1,640 | `.md` | none | ALLOW / A0 |
| `docs/MTG_DATASET_ACCESS_REQUEST.md` | 4,429 | 2,183 | `.md` | MTG-Jamendo | ALLOW_WITH_ATTRIBUTION / A1 |
| `docs/MUSIC_SIMILARITY_METHODOLOGY.md` | 3,438 | 1,832 | `.md` | none | ALLOW / A0 |
| `docs/PHASE2_PLAN.md` | 7,380 | 3,386 | `.md` | none | ALLOW / A0 |
| `docs/RESEARCH_FAQ.md` | 22,096 | 8,164 | `.md` | none | ALLOW / A0 |
| `docs/RESEARCH_METHODOLOGY.md` | 6,505 | 3,294 | `.md` | none | ALLOW / A0 |
| `docs/RESEARCH_REPORT_GENERATOR.md` | 2,847 | 1,694 | `.md` | none | ALLOW / A0 |
| `docs/USER_GUIDE.md` | 5,955 | 2,951 | `.md` | none | ALLOW / A0 |
| `docs/VIETNAMESE_GLOSSARY.md` | 13,002 | 5,029 | `.md` | none | ALLOW / A0 |
| `ML_DESIGN.md` | 14,668 | 6,276 | `.md` | none | ALLOW / A0 |
| `notebooks/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `notebooks/01_dataset_exploration.ipynb` | 81,332 | 53,892 | `.ipynb` | MTG metadata | RESEARCH_ONLY / R1 |
| `notebooks/02_audio_feature_analysis.ipynb` | 104,507 | 65,285 | `.ipynb` | synthetic demo | ALLOW / A2 |
| `notebooks/03_statistical_analysis.ipynb` | 92,967 | 58,329 | `.ipynb` | synthetic demo | ALLOW / A2 |
| `notebooks/04_clustering_and_pca.ipynb` | 126,347 | 87,291 | `.ipynb` | synthetic demo | ALLOW / A2 |
| `notebooks/05_genre_classification.ipynb` | 17,185 | 3,890 | `.ipynb` | synthetic demo | ALLOW / A2 |
| `outputs/charts/01_dataset_overview.png` | 92,330 | 82,967 | `.png` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/charts/02_genre_distribution.png` | 128,560 | 112,359 | `.png` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/charts/03_artist_distribution.png` | 68,117 | 58,099 | `.png` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/charts/04_license_distribution.png` | 89,493 | 78,150 | `.png` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/charts/05_tag_frequency.png` | 137,638 | 123,698 | `.png` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/charts/06_multilabel_distribution.png` | 83,627 | 73,530 | `.png` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/exports/ephemeral_audio_features.csv` | 2,222 | 915 | `.csv` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/ephemeral_audio_features_provenance.json` | 2,186 | 621 | `.json` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/research_provenance.json` | 582 | 397 | `.json` | MTG provenance | RESEARCH_ONLY / R1 |
| `outputs/exports/synthetic_classification_comparison.csv` | 825 | 411 | `.csv` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_classification_comparison_provenance.json` | 1,208 | 505 | `.json` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_correlations_fdr.csv` | 14,738 | 3,544 | `.csv` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_correlations_fdr_provenance.json` | 1,239 | 515 | `.json` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_descriptive_stats.csv` | 1,964 | 1,017 | `.csv` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_descriptive_stats_provenance.json` | 1,249 | 519 | `.json` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_kmeans_assignments.csv` | 11,697 | 2,339 | `.csv` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_kmeans_assignments_provenance.json` | 1,091 | 479 | `.json` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_per_label_evaluation.csv` | 500 | 263 | `.csv` | synthetic fixture | ALLOW / A2 |
| `outputs/exports/synthetic_per_label_evaluation_provenance.json` | 1,160 | 492 | `.json` | synthetic fixture | ALLOW / A2 |
| `outputs/reports/clustering_report.md` | 830 | 609 | `.md` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/reports/dataset_overview.md` | 1,035 | 723 | `.md` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/reports/exploratory_analysis.md` | 981 | 657 | `.md` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/reports/final_research_report.html` | 6,797 | 3,402 | `.html` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/reports/final_research_report.md` | 6,181 | 3,078 | `.md` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/reports/model_evaluation_report.md` | 795 | 612 | `.md` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/reports/pca_report.md` | 780 | 582 | `.md` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/reports/statistical_analysis.md` | 977 | 707 | `.md` | mixed/unclear | REQUIRES_REVIEW / R3 |
| `outputs/tables/verified_license_distribution.csv` | 135 | 100 | `.csv` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/tables/verified_top_genres.csv` | 242 | 179 | `.csv` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/tables/verified_top_instruments.csv` | 251 | 174 | `.csv` | MTG aggregate | RESEARCH_ONLY / R1 |
| `outputs/tables/verified_top_moodthemes.csv` | 222 | 163 | `.csv` | MTG aggregate | RESEARCH_ONLY / R1 |
| `packages.txt` | 19 | 21 | `.txt` | none | ALLOW / A0 |
| `pages/01_Overview.py` | 5,962 | 2,237 | `.py` | none | ALLOW / A0 |
| `pages/02_Dataset_Explorer.py` | 9,346 | 3,022 | `.py` | none | ALLOW / A0 |
| `pages/03_Audio_Features.py` | 2,750 | 1,277 | `.py` | none | ALLOW / A0 |
| `pages/04_Statistical_Analysis.py` | 11,420 | 4,107 | `.py` | none | ALLOW / A0 |
| `pages/05_Correlation_Analysis.py` | 6,082 | 2,494 | `.py` | none | ALLOW / A0 |
| `pages/06_KMeans_Clustering.py` | 7,371 | 2,892 | `.py` | none | ALLOW / A0 |
| `pages/07_PCA_Analysis.py` | 6,352 | 2,683 | `.py` | none | ALLOW / A0 |
| `pages/08_Genre_Classification.py` | 6,801 | 2,883 | `.py` | none | ALLOW / A0 |
| `pages/09_Model_Evaluation.py` | 8,054 | 3,130 | `.py` | none | ALLOW / A0 |
| `pages/10_Audio_Analyzer.py` | 5,309 | 2,319 | `.py` | none | ALLOW / A0 |
| `pages/11_Research_FAQ.py` | 20,630 | 7,255 | `.py` | none | ALLOW / A0 |
| `pages/12_Listener_Trends.py` | 21,256 | 6,890 | `.py` | none | ALLOW / A0 |
| `pages/13_Music_Similarity.py` | 7,538 | 2,980 | `.py` | none | ALLOW / A0 |
| `pages/14_Research_Reports.py` | 6,595 | 2,645 | `.py` | none | ALLOW / A0 |
| `PROJECT_SPEC.md` | 13,523 | 5,421 | `.md` | multi-source | ALLOW_WITH_ATTRIBUTION / A1 |
| `pyproject.toml` | 1,108 | 567 | `.toml` | none | ALLOW / A0 |
| `README.md` | 12,889 | 5,686 | `.md` | none | ALLOW / A0 |
| `reports/archive_readiness_audit.json` | 1,041 | 486 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/audio_validation.md` | 3,200 | 1,612 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/figures/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.json` | 5,173 | 1,930 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.md` | 6,802 | 2,994 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/FINAL_STAGED_RELEASE_AUDIT.json` | 5,368 | 1,859 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/FINAL_STAGED_RELEASE_AUDIT.md` | 7,569 | 3,342 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/FINAL_VIETNAMESE_RELEASE_READINESS.md` | 9,445 | 4,195 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/GITHUB_RELEASE_READINESS.json` | 2,055 | 907 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/GITHUB_RELEASE_READINESS.md` | 1,900 | 1,164 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/license_audit.md` | 3,232 | 1,690 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/MASTER_IMPLEMENTATION_BASELINE.md` | 3,839 | 2,074 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md` | 3,323 | 1,919 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/metadata_audit.md` | 7,393 | 3,094 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/metrics/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `reports/multisource/ARCHITECTURE_PROPOSAL.md` | 20,888 | 9,347 | `.md` | multi-source internal audit | REQUIRES_REVIEW / R3 |
| `reports/multisource/IMPLEMENTATION_ROADMAP.md` | 8,765 | 4,444 | `.md` | multi-source internal audit | REQUIRES_REVIEW / R3 |
| `reports/multisource/LICENSE_MATRIX.md` | 10,396 | 4,738 | `.md` | multi-source policy | ALLOW_WITH_ATTRIBUTION / A1 |
| `reports/multisource/phase-2a/PHASE_2A1_ENVIRONMENT_DIAGNOSTIC.md` | 11,155 | 3,757 | `.md` | environment/internal report | REQUIRES_REVIEW / R3 |
| `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md` | 10,852 | 4,186 | `.md` | internal report | REQUIRES_REVIEW / R3 |
| `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md` | 23,162 | 9,719 | `.md` | internal report | REQUIRES_REVIEW / R3 |
| `reports/multisource/PHASE_0_AUDIT.md` | 29,458 | 12,176 | `.md` | internal report | REQUIRES_REVIEW / R3 |
| `reports/multisource/PHASE_2A_BASELINE.md` | 5,963 | 2,855 | `.md` | internal report | REQUIRES_REVIEW / R3 |
| `reports/multisource/PHASE_2A_EXECUTION_REPORT.md` | 12,422 | 5,433 | `.md` | internal report | REQUIRES_REVIEW / R3 |
| `reports/multisource/RISK_REGISTER.md` | 11,895 | 5,327 | `.md` | internal report | REQUIRES_REVIEW / R3 |
| `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md` | 25,556 | 10,125 | `.md` | multi-source policy | ALLOW_WITH_ATTRIBUTION / A1 |
| `reports/multisource/STORAGE_ESTIMATES.md` | 11,581 | 5,226 | `.md` | internal report | REQUIRES_REVIEW / R3 |
| `reports/PHASE2_1_FINAL_REPORT.md` | 8,639 | 3,301 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE2_2_FINAL_REPORT.md` | 14,439 | 5,753 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE2_FINAL_REPORT.md` | 16,535 | 6,794 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json` | 4,004 | 1,938 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md` | 12,321 | 5,673 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.json` | 6,654 | 2,229 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.md` | 7,929 | 3,349 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE5_VISUAL_QA_AUDIT.json` | 5,938 | 2,885 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE5_VISUAL_QA_AUDIT.md` | 13,566 | 6,012 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.json` | 3,703 | 1,666 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.md` | 6,776 | 3,321 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.json` | 3,769 | 1,853 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md` | 11,731 | 5,489 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.json` | 8,212 | 3,781 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.md` | 9,789 | 5,001 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.json` | 22,303 | 4,513 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.md` | 14,725 | 6,407 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.json` | 7,416 | 3,352 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.md` | 14,343 | 6,487 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.json` | 13,008 | 4,175 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.md` | 13,785 | 6,162 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.json` | 9,182 | 3,968 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.md` | 14,484 | 7,034 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.json` | 7,877 | 3,425 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md` | 12,549 | 5,999 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json` | 6,844 | 3,302 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md` | 22,108 | 9,482 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/pilot_integrity_audit.md` | 1,290 | 838 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json` | 3,867 | 1,852 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md` | 9,144 | 4,096 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.json` | 4,206 | 1,932 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.md` | 2,681 | 1,558 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `reports/VIETNAMIZATION_AUDIT.json` | 2,822 | 1,485 | `.json` | project report | REQUIRES_REVIEW / R3 |
| `reports/VIETNAMIZATION_AUDIT.md` | 6,385 | 3,290 | `.md` | project report | REQUIRES_REVIEW / R3 |
| `requirements-lock.txt` | 1,913 | 1,012 | `.txt` | none | ALLOW / A0 |
| `requirements.txt` | 480 | 304 | `.txt` | none | ALLOW / A0 |
| `RESEARCH_PLAN.md` | 10,820 | 4,730 | `.md` | none | ALLOW / A0 |
| `scripts/build_notebooks.py` | 19,301 | 6,086 | `.py` | none | ALLOW / A0 |
| `scripts/package_release.py` | 9,503 | 3,181 | `.py` | none | ALLOW / A0 |
| `src/__init__.py` | 34 | 36 | `.py` | none | ALLOW / A0 |
| `src/audio/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/audio/__init__.py` | 62 | 64 | `.py` | none | ALLOW / A0 |
| `src/audio/validator.py` | 6,545 | 1,738 | `.py` | none | ALLOW / A0 |
| `src/classification/__init__.py` | 986 | 364 | `.py` | none | ALLOW / A0 |
| `src/classification/benchmark.py` | 25,440 | 6,516 | `.py` | none | ALLOW / A0 |
| `src/classification/multilabel.py` | 13,442 | 4,180 | `.py` | none | ALLOW / A0 |
| `src/clustering/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/clustering/__init__.py` | 47 | 49 | `.py` | none | ALLOW / A0 |
| `src/clustering/kmeans_pipeline.py` | 4,472 | 1,524 | `.py` | none | ALLOW / A0 |
| `src/config.py` | 5,603 | 1,964 | `.py` | none | ALLOW / A0 |
| `src/data/__init__.py` | 78 | 74 | `.py` | none | ALLOW / A0 |
| `src/data/adapters/__init__.py` | 1,194 | 410 | `.py` | none | ALLOW / A0 |
| `src/data/adapters/base_adapter.py` | 14,164 | 4,365 | `.py` | none | ALLOW / A0 |
| `src/data/adapters/dataset_registry.py` | 3,490 | 1,165 | `.py` | none | ALLOW / A0 |
| `src/data/adapters/fma_adapter.py` | 11,176 | 3,366 | `.py` | FMA source code | ALLOW / A0 |
| `src/data/adapters/gtzan_adapter.py` | 12,504 | 3,633 | `.py` | GTZAN source code | ALLOW / A0 |
| `src/data/adapters/magnatagatune_adapter.py` | 13,035 | 3,914 | `.py` | MagnaTagATune source code | ALLOW / A0 |
| `src/data/adapters/mtg_adapter.py` | 6,584 | 2,286 | `.py` | MTG source code | ALLOW / A0 |
| `src/dimensionality/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/dimensionality_reduction/__init__.py` | 44 | 46 | `.py` | none | ALLOW / A0 |
| `src/dimensionality_reduction/pca_pipeline.py` | 3,953 | 1,324 | `.py` | none | ALLOW / A0 |
| `src/eda/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/evaluation/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/evaluation/__init__.py` | 63 | 62 | `.py` | none | ALLOW / A0 |
| `src/evaluation/metrics.py` | 9,456 | 2,298 | `.py` | none | ALLOW / A0 |
| `src/feature_extraction/__init__.py` | 1,012 | 366 | `.py` | none | ALLOW / A0 |
| `src/feature_extraction/extractor.py` | 10,454 | 2,883 | `.py` | none | ALLOW / A0 |
| `src/feature_extraction/pipeline.py` | 15,010 | 4,438 | `.py` | none | ALLOW / A0 |
| `src/features/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/i18n/__init__.py` | 588 | 293 | `.py` | none | ALLOW / A0 |
| `src/i18n/vi.py` | 19,580 | 6,848 | `.py` | none | ALLOW / A0 |
| `src/ingestion/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/ingestion/__init__.py` | 48 | 50 | `.py` | none | ALLOW / A0 |
| `src/ingestion/archive_pilot.py` | 19,149 | 5,035 | `.py` | none | ALLOW / A0 |
| `src/ingestion/channels.py` | 3,930 | 1,484 | `.py` | none | ALLOW / A0 |
| `src/ingestion/licenses.py` | 13,644 | 4,381 | `.py` | none | ALLOW / A0 |
| `src/ingestion/metadata.py` | 14,084 | 4,120 | `.py` | none | ALLOW / A0 |
| `src/ingestion/pilot.py` | 4,850 | 1,630 | `.py` | none | ALLOW / A0 |
| `src/listener_analytics/__init__.py` | 1,295 | 506 | `.py` | none | ALLOW / A0 |
| `src/listener_analytics/analytics.py` | 30,718 | 8,733 | `.py` | none | ALLOW / A0 |
| `src/listener_analytics/privacy.py` | 5,035 | 2,091 | `.py` | none | ALLOW / A0 |
| `src/listener_analytics/schemas.py` | 9,516 | 2,536 | `.py` | none | ALLOW / A0 |
| `src/modeling/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/preprocessing/__init__.py` | 91 | 82 | `.py` | none | ALLOW / A0 |
| `src/preprocessing/dataset_builder.py` | 20,326 | 5,558 | `.py` | none | ALLOW / A0 |
| `src/reporting/__init__.py` | 96 | 79 | `.py` | none | ALLOW / A0 |
| `src/reporting/generator.py` | 18,393 | 6,520 | `.py` | none | ALLOW / A0 |
| `src/services/__init__.py` | 78 | 75 | `.py` | none | ALLOW / A0 |
| `src/services/advanced_statistics.py` | 42,261 | 11,172 | `.py` | none | ALLOW / A0 |
| `src/services/analytics_service.py` | 8,851 | 3,052 | `.py` | none | ALLOW / A0 |
| `src/services/backup_dataset_service.py` | 2,841 | 997 | `.py` | none | ALLOW / A0 |
| `src/services/music_similarity.py` | 17,106 | 5,875 | `.py` | none | ALLOW / A0 |
| `src/services/research_faq_content.py` | 51,206 | 15,613 | `.py` | none | ALLOW / A0 |
| `src/services/research_report_generator.py` | 36,734 | 11,230 | `.py` | none | ALLOW / A0 |
| `src/statistical_analysis/__init__.py` | 70 | 70 | `.py` | none | ALLOW / A0 |
| `src/statistical_analysis/correlation.py` | 3,026 | 1,215 | `.py` | none | ALLOW / A0 |
| `src/statistical_analysis/stats.py` | 4,639 | 1,557 | `.py` | none | ALLOW / A0 |
| `src/validation/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/validation/__init__.py` | 72 | 71 | `.py` | none | ALLOW / A0 |
| `src/validation/splits.py` | 6,001 | 1,833 | `.py` | none | ALLOW / A0 |
| `src/visualization/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `src/visualization/__init__.py` | 82 | 77 | `.py` | none | ALLOW / A0 |
| `src/visualization/listener_charts.py` | 8,570 | 2,497 | `.py` | none | ALLOW / A0 |
| `src/visualization/plotly_charts.py` | 13,593 | 4,597 | `.py` | none | ALLOW / A0 |
| `src/visualization/similarity_charts.py` | 4,541 | 1,851 | `.py` | none | ALLOW / A0 |
| `src/visualization/static_charts.py` | 9,991 | 3,470 | `.py` | none | ALLOW / A0 |
| `tests/conftest.py` | 215 | 150 | `.py` | none | ALLOW / A0 |
| `tests/dashboard/test_streamlit_smoke.py` | 4,102 | 1,399 | `.py` | none | ALLOW / A0 |
| `tests/integration/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `tests/integration/test_backup_datasets_e2e.py` | 4,676 | 1,865 | `.py` | none | ALLOW / A0 |
| `tests/integration/test_end_to_end_pipeline.py` | 3,574 | 1,329 | `.py` | none | ALLOW / A0 |
| `tests/leakage/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `tests/leakage/test_split_leakage.py` | 17,037 | 4,487 | `.py` | none | ALLOW / A0 |
| `tests/unit/.gitkeep` | 0 | 2 | none | none | ALLOW / A0 |
| `tests/unit/test_advanced_statistics.py` | 5,508 | 1,966 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_archive_pilot.py` | 12,609 | 3,217 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_audio_manifest.py` | 3,408 | 1,200 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_audio_validation.py` | 2,593 | 1,023 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_cloud_deployment_readiness.py` | 5,650 | 2,079 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_dataset_adapters.py` | 7,080 | 2,468 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_feature_cache_and_mel.py` | 3,683 | 1,292 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_feature_extraction.py` | 3,446 | 1,197 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_license_parser.py` | 4,232 | 1,055 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_listener_trends.py` | 10,678 | 3,138 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_localization_vi.py` | 3,625 | 1,552 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_metadata_parser.py` | 2,243 | 867 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_ml_benchmark_and_single_label.py` | 11,932 | 3,266 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_model_accuracy.py` | 2,147 | 744 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_music_similarity.py` | 10,678 | 2,877 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_notebooks.py` | 1,498 | 737 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_release_packaging.py` | 7,777 | 2,200 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_reporting_and_exports.py` | 3,090 | 1,210 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_research_faq.py` | 7,902 | 3,032 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_research_report_generator.py` | 2,397 | 1,123 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_stats_clustering_pca.py` | 4,135 | 1,466 | `.py` | none | ALLOW / A0 |
| `tests/unit/test_track_uniqueness.py` | 1,173 | 519 | `.py` | none | ALLOW / A0 |
| `tests/validation/test_pdf_regression_phase8_1.py` | 2,923 | 1,323 | `.py` | none | ALLOW / A0 |
| `tests/validation/test_platform_security_phase8_3.py` | 5,350 | 1,927 | `.py` | none | ALLOW / A0 |
| `tests/validation/test_similarity_and_analytics_validation.py` | 9,148 | 3,360 | `.py` | none | ALLOW / A0 |
| `tests/validation/test_statistical_edge_cases_phase8_1.py` | 7,612 | 2,748 | `.py` | none | ALLOW / A0 |
| `tests/validation/test_statistical_independent_validation.py` | 15,757 | 5,286 | `.py` | none | ALLOW / A0 |

**Inventory classification totals:** ALLOW 182; ALLOW_WITH_ATTRIBUTION 6; RESEARCH_ONLY 16; REQUIRES_REVIEW 69.

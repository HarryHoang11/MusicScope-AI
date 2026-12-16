# PHASE 2A.2 — Release Blocker Resolution Plan

## 1. Executive Summary

This is a read-only assessment of the existing release archive and the prior
`PHASE_2A1_RELEASE_DISPOSITION_REPORT.md`. No packaging, data, source, test,
checksum, or archive changes were made.

The archive integrity baseline is internally consistent: its SHA-256 matches
the checksum file, all 273 ZIP entries pass CRC validation, and no duplicate
entry names were found. Integrity does not establish licensing or release
readiness.

The prior disposition identifies 19 entries on hold for data provenance or
redistribution review and 77 entries marked internal-only. Local governance
documents record the relevant dataset licenses, but do not establish that each
specific manifest, identifier/hash audit, cached chart/table, or report may be
redistributed. The internal-only items include environment/workflow details,
audit history, planning records, and unverified generated reports. The project
also has no root `LICENSE`, README software-license grant, complete third-party
license/notice inventory, or verified provenance for every packaged visual
asset.

**Recommendation:** do not treat the current ZIP as releasable. Obtain the
dataset/license-owner and project-owner decisions below, exclude or
individually clear held/internal material, reconcile the remaining count
discrepancy, then conduct a fresh content audit of a release built from an
approved, clean source state.

## 2. Initial Git and ZIP Baseline

Captured before creating this report:

| Check | Initial result |
|---|---|
| Branch | `phase-8-accuracy-reliability` |
| HEAD | `73f7ac27ff444595f909bdb3351f3645da25230a` |
| ZIP | `dist/MusicScope_AI_Complete.zip`, 1,500,082 bytes |
| ZIP last modified | `2026-12-12T15:14:09.2014297+07:00` |
| ZIP SHA-256 | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` |
| Checksum file | `dist/MusicScope_AI_SHA256.txt` |
| Checksum contents | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d  MusicScope_AI_Complete.zip` |
| Digest comparison | Match |
| ZIP entries / uncompressed bytes | 273 / 2,801,128 |
| CRC | Pass (`ZipFile.testzip()` returned no bad entry) |
| Duplicate ZIP entry names | 0 |
| Requested report existed initially | No |

Initial `git status --short` (pre-existing dirty state; preserved):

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

The existing `dist/MusicScope_AI_SHA256.txt` was already marked modified at
baseline. Its recorded content matches the ZIP digest, but this audit does not
claim it matches the committed version.

## 3. Audit of the 19 HOLD Entries

### Evidence baseline and limits

The prior disposition report classifies the following 19 exact archive paths as
`HOLD — INSUFFICIENT EVIDENCE`. The local `LICENSE_MATRIX.md`, `DATASET_CARD.md`,
`docs/DATA_DICTIONARY.md`, dataset registry, source manifests, and audit reports
identify source datasets and summarize license conditions. They do not provide
an authoritative license-owner ruling for redistribution of each packaged
derived artifact. Aggregate statistics are not presumed redistributable merely
because they contain no audio.

| # | Archive path | Content / source | Local license and attribution evidence | Missing evidence and condition to close HOLD |
|---:|---|---|---|---|
| 1 | `data/manifests/mtg_jamendo_manifest.json` | Operational metadata summary: source hashes, counts, status and pilot counts; no audio or full track rows are represented in the manifest itself. Source: MTG-Jamendo. | `DATASET_CARD.md` and `configs/datasets/datasets_registry.yaml` identify metadata as CC BY-NC-SA 4.0, requiring attribution, non-commercial use and ShareAlike for adaptations; individual audio records have separate track licenses. | Obtain artifact-specific permission/owner decision covering this summary, its identifiers/hashes and distribution context; attach attribution/ShareAlike notice if required; reconcile `track_count_usable=36,367` with the other counts. |
| 2 | `data/manifests/magnatagatune_manifest.json` | Metadata verification summary for annotations and clip-info files; reports 25,863 metadata records, 21,642 usable records and no local audio. Source: MagnaTagATune/MIRG and Magnatune. | Registry records academic/research-only status and non-commercial use. `LICENSE_MATRIX.md` records CC BY-NC-SA 3.0 for source audio and attribution to Law et al. and Magnatune, but the exact redistribution terms for this manifest/metadata summary are not established locally. | Obtain exact upstream terms for the represented metadata and written owner/license review of redistribution; resolve the manifest’s `artist_count=230` versus other local documentation’s 270; preserve required citation and any ShareAlike condition. Confirm Echo Nest-derived material is not represented. |
| 3 | `data/manifests/fma_small_manifest.json` | Metadata verification summary for FMA Small; reports 8,000 tracks and 2,309 artists, but no local audio. Source: FMA metadata. | `LICENSE_MATRIX.md` and registry describe CC BY 4.0 metadata and per-track CC audio licenses; attribution to Defferrard et al. is required. | The manifest does not prove a per-track redistribution filter or permissions for the particular derived fields. Obtain an artifact-specific metadata license review, record attribution, confirm Echo Nest files are absent, and demonstrate per-track license filtering wherever track-level material is included. |
| 4 | `data/splits/split_audit.json` | Derived split counts, source track/artist identifiers, audio checksums, and overlap audit; no audio payload. Source: MTG-Jamendo metadata and source checksum records. | MTG metadata is documented as CC BY-NC-SA 4.0; source audio has individual terms. Split report status is `PASS`, while its checksum section records cross-split duplicates and a warning. A `PASS` for ID/artist partitions is not a license grant or a checksum-uniqueness pass. | Decide whether identifiers and audio hashes may be redistributed; obtain required attribution/ShareAlike determination; provide the exact source snapshot and generation record; ensure public statements distinguish ID disjointness from audio-hash collisions. |
| 5 | `notebooks/01_dataset_exploration.ipynb` | Executable analysis and cached aggregate outputs sourced from MTG metadata, license and split summaries; prior audit found no cached track-level table in the notebook. | Source metadata license is documented as CC BY-NC-SA 4.0; attribution, non-commercial scope and ShareAlike may apply. | Verify every cached cell/output and embedded artifact against the notebook source commit and dataset snapshot; get artifact-specific redistribution review; include attribution/ShareAlike notice; clear the notebook only after cached output provenance is reproducible. |
| 6 | `outputs/exports/research_provenance.json` | Small provenance record for an MTG research-report bundle; names source commit and a creation timestamp, but has no per-output artifact map or license field. | MTG metadata CC BY-NC-SA 4.0; attribution and non-commercial/ShareAlike conditions are documented in local governance records. | Add/verify an artifact-to-source and transformation map, clarify whether `eligible_licenses=36664` means matched eligible catalog tracks, attach license/attribution basis, and obtain owner approval for publishing the provenance record. |
| 7 | `outputs/charts/01_dataset_overview.png` | Aggregate chart derived from dataset overview statistics; source is MTG metadata. | MTG metadata CC BY-NC-SA 4.0; no chart-specific attribution/permission record is present. | Record exact source file, filters, generator/version and date; obtain review of redistribution of this aggregate; embed/ship attribution notice as required. |
| 8 | `outputs/charts/02_genre_distribution.png` | Aggregate genre/tag counts derived from MTG labels. | Same MTG metadata CC BY-NC-SA 4.0 conditions; no per-chart license/provenance record. | Same chart-level lineage, license-owner review and attribution/ShareAlike determination as #7. |
| 9 | `outputs/charts/03_artist_distribution.png` | Aggregate artist distribution derived from MTG metadata. | Same MTG metadata CC BY-NC-SA 4.0 conditions; no per-chart license/provenance record. | Same chart-level lineage, license-owner review and attribution/ShareAlike determination as #7; specifically review whether the plotted grouping exposes identifiable source metadata. |
| 10 | `outputs/charts/04_license_distribution.png` | Aggregate counts of source track license categories, not the complete per-track license file. | Individual track licenses differ; dataset metadata license does not by itself resolve rights in the derived distribution. The local license audit documents the counting policy but is not a permission from the rights holders. | Link the chart to the exact license-audit snapshot and category filter; obtain review of redistributing the derived counts and include source/license attribution as required. |
| 11 | `outputs/charts/05_tag_frequency.png` | Aggregate frequencies of MTG tag labels. | MTG metadata CC BY-NC-SA 4.0; no chart-specific notice or source snapshot in the image. | Record source and transformations; obtain specific redistribution decision and retain attribution/ShareAlike notice if required. |
| 12 | `outputs/charts/06_multilabel_distribution.png` | Aggregate label-count distribution derived from MTG metadata. | MTG metadata CC BY-NC-SA 4.0; no chart-specific notice or source snapshot. | Record source and transformations; obtain specific redistribution decision and retain attribution/ShareAlike notice if required. |
| 13 | `outputs/tables/verified_license_distribution.csv` | Aggregate license-category counts; no evidence it contains full source license rows. | Per-track licenses govern source tracks; local aggregate does not establish universal permission. | Record input snapshot, eligibility rules and generation date; obtain review for aggregate redistribution and include attribution/notice. |
| 14 | `outputs/tables/verified_top_genres.csv` | Aggregate top-genre labels and counts from MTG metadata. | MTG metadata CC BY-NC-SA 4.0; no table-level provenance/attribution sidecar. | Record source, filters and generator; obtain artifact-specific permission and attribution/ShareAlike determination. |
| 15 | `outputs/tables/verified_top_instruments.csv` | Aggregate instrument-tag labels and counts from MTG metadata. | MTG metadata CC BY-NC-SA 4.0; no table-level provenance/attribution sidecar. | Same as #14. |
| 16 | `outputs/tables/verified_top_moodthemes.csv` | Aggregate mood/theme labels and counts from MTG metadata. | MTG metadata CC BY-NC-SA 4.0; no table-level provenance/attribution sidecar. | Same as #14. |
| 17 | `outputs/reports/dataset_overview.md` | Generated aggregate report; timestamp `2026-11-28T08:09:27.940513+00:00`; says 55,609 metadata tracks and 36,664 eligible tracks matched to 55,701 license records. Source commit is stated. | Source metadata CC BY-NC-SA 4.0; attribution is not sufficient by itself to establish the report’s redistribution permission. | Reconcile numbers and definitions with the 12/05 manifest, supply generator/input hashes, and get owner/license review of this derived report and its notices. |
| 18 | `outputs/reports/final_research_report.md` | Generated aggregate research report; same 2026-11-28 generation run; says 55,609 metadata tracks and 36,728 eligible license records, and states audio is blocked and no real model result exists. | Source metadata CC BY-NC-SA 4.0; local report text also states non-commercial research use and attribution, but does not establish artifact permission. | Reconcile the 36,728 versus 36,664 population wording; provide report-level lineage and a license-owner disposition; correct/approve claims before public distribution. |
| 19 | `outputs/reports/final_research_report.html` | HTML rendering of the same generated research report and claims as #18. | Same source and conditions as #18; HTML is a separately packaged artifact. | Verify it is generated from the same approved source, check embedded content and metadata, reconcile claims, and obtain the same artifact-specific disposition and notices as #18. |

### Dataset-specific policy implications

- **MTG-Jamendo:** Local materials describe metadata as CC BY-NC-SA 4.0 and each audio item as separately licensed. `reports/license_audit.md` classifies 36,728 entries as eligible for the project’s non-commercial research/pilot filter and 18,973 as excluded/review. This internal eligibility label is not a blanket grant to redistribute every derived artifact or to use it commercially.
- **MagnaTagATune:** Local records indicate non-commercial/ShareAlike restrictions and required attribution. The manifest’s data does not establish permission for derived summaries. The no-Echo-Nest/Spotify exclusion must be verified for any data it summarizes.
- **FMA:** Metadata is documented as CC BY 4.0, but audio rights are per track. A manifest count is not proof every track or derived artifact is shareable. Verify track-level terms and required attribution.
- The project’s own `LICENSE_MATRIX.md` is an internal governance record, not a substitute for the upstream license text or written rights-holder consent. External terms were not fetched for this read-only local assessment.

## 4. Dataset Count Reconciliation

| Count | Definition supported by local evidence | Source / time / filter | Reconciliation and status |
|---:|---|---|---|
| 55,609 | Rows in `raw_30s_cleantags_50artists.tsv` and corresponding metadata catalog; 3,565 artists and 195 tags. | `reports/metadata_audit.md`: MTG commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`, downloaded/audited `2026-11-28T02:57:26.562380+00:00`; dataset card says tags with fewer than 50 distinct artists were filtered. | This is the cleaned 50-artist metadata population, not the full `audio_licenses.txt` record count. |
| 55,701 | Full `audio_licenses.txt` / `audio_licenses.csv` license-entry population; the dataset card also records 55,701 `raw_30s.tsv` records before the 50-artist clean-tag filtering. | `reports/license_audit.md`: audit time `2026-11-28T02:59:41.195559+00:00`; 55,701 unique paths, no duplicates. Eligibility is classified per license URL. | The local data dictionary states 92 IDs are outside the 55,609 clean-tags catalog. Thus the two base counts represent different populations. |
| 36,728 | License entries classified `ELIGIBLE`: CC BY, CC BY-SA, CC BY-NC, CC BY-NC-SA; excludes ND, NC-ND and unrecognized/other terms under the documented conservative project rule. | `reports/license_audit.md`, from the 55,701-entry license audit; 36,728 is 65.94%. Local report timestamp above. | Full-population eligible license entries, not necessarily rows in the clean 50-artist catalog, and not a redistribution permission. |
| 36,664 | Eligible license records intersecting the 55,609-row clean-tags catalog. | `reports/license_audit.md` records 55,609 matched records with 36,664 eligible; `docs/DATA_DICTIONARY.md` explains 64 eligible entries occur among the 92 IDs outside the clean-tags catalog, with the remaining 28 excluded/review. `outputs/reports/dataset_overview.md` was generated `2026-11-28T08:09:27.940513+00:00`. | Reconciles with 36,728: 36,728 − 64 = 36,664. `outputs/exports/research_provenance.json` uses the key `eligible_licenses` for 36,664, which is ambiguous; it is dated `2026-11-28T08:09:28.426407+00:00`. Clarify the field’s population. |
| 36,367 | `track_count_usable` in `data/manifests/mtg_jamendo_manifest.json`, verified `2026-12-05T09:01:01.870640+00:00`. | `src/data/adapters/mtg_adapter.py`: `load_metadata(clean_only=True)` filters to `eligibility_decision == "ELIGIBLE"` and non-empty `genre_tags`; `track_count_usable` is the resulting row count. The manifest separately records 55,609 metadata tracks and 36,728 eligible license records. | The code reveals a narrower intended population than the license-only count, but local evidence does not provide a row-count audit showing how many of the 36,664 matched eligible catalog rows have non-empty genre tags, nor the exact input snapshot used on 12/05. The 297-row difference is therefore **UNRESOLVED**; do not state it is explained without reproducing the count from the recorded data hash and exact filters. |

The 2026-11-28 generated reports predate the 2026-12-05 manifest. No source data was changed or reprocessed for this plan; the count check is based on the artifact fields and code/documentation already present. The precise generation run and input hash for every cached chart/table/report remain missing.

## 5. Internal-Only Disposition — 77 Entries

The prior audit’s 77 `INTERNAL_ONLY` entries are grouped below. The counts
reconcile to the appendix of `PHASE_2A1_RELEASE_DISPOSITION_REPORT.md`.

| Group | Count and archive paths | Rationale | Recommended disposition |
|---|---:|---|---|
| Local environment disclosure | 1: `data/manifests/audio_channel_probe.json` | Contains local archive/disk-capacity and probe/status fields. No credential value is established by the prior audit; field values should not be exposed in a public release. | Exclude as-is. If operational schema is useful publicly, publish a sanitized version after field-level review and owner approval. |
| Internal audit reports | 61: all `reports/**` entries in the prior archive inventory, including release/phase audits, risk records, and placeholders | Internal findings, workflow history, paths, status assertions and potentially stale conclusions. The prior audit notes that `reports/multisource/RISK_REGISTER.md` does not fully reflect later packaging controls. | Keep internal and exclude from the public package as-is. A separate sanitized, current public summary may be considered after owner approval. |
| Development workflow metadata | 1: `.github/modernize/canvas-musicscope-phase-2a1.json` | Contains workspace source-path field and task/delegation/status/timestamp state. Actual path value is deliberately not reproduced here. | Exclude as-is. Sanitize only if the workflow artifact has a public purpose and the project owner approves. |
| Backup and planning documents | 9: `ACCEPTANCE_CRITERIA.md`, `BACKUP_DATASET_AUDIT.md`, `BACKUP_DATASET_IMPLEMENTATION_REPORT.md`, `DATASET_CARD.md`, `docs/MTG_DATASET_ACCESS_REQUEST.md`, `docs/PHASE2_PLAN.md`, `docs/USER_GUIDE.md`, `PROJECT_SPEC.md`, `RESEARCH_PLAN.md` | Planning, access, environment and dataset-governance material; some statements reflect development-stage assumptions rather than release-approved terms. The names alone do not prove a violation. | Keep internal/exclude as-is. Re-author only the user-facing material needed for a public release, sanitize it and obtain owner approval. |
| Unverified generated reports | 5: `outputs/reports/clustering_report.md`, `outputs/reports/exploratory_analysis.md`, `outputs/reports/model_evaluation_report.md`, `outputs/reports/pca_report.md`, `outputs/reports/statistical_analysis.md` | Prior audit found status text indicating audio/model evaluation is not verified; these files do not establish valid real-data performance. | Exclude as-is. Retain only after data source and synthetic/real status are verified, report claims are regenerated/reviewed, and owner approves publication. |

No item in this group is recommended for unconditional public release. This is
a release-disposition recommendation, not an instruction to delete or alter
files.

## 6. Software License Assessment

| Area | Evidence found | Gap / required decision |
|---|---|---|
| Project code license | No root `LICENSE` exists or is tracked. The ZIP inventory contains no root `LICENSE`. | **OWNER DECISION REQUIRED.** The project owner must select the license for project-authored code and confirm its scope. This plan does not choose a license. |
| README license statement | `README.md` describes data sources, MTG dataset terms and deployment instructions, but does not grant a license to MusicScope AI code. Its “ready to release” wording is not itself a license grant. | Add a clear project license statement only after owner decision, and distinguish code license from dataset/data-derived artifact terms. |
| Third-party libraries | `requirements.txt`, `requirements-lock.txt` and `pyproject.toml` identify runtime and transitive Python dependencies. | No complete SBOM or bundled third-party license/NOTICE inventory was identified in the release evidence. Produce a version-specific dependency license inventory, review obligations and include required notices before release. Dependency names/versions alone do not establish each license’s attribution requirements. |
| UI icons, fonts and other assets | `dashboard/theme.py` defines CSS colors/layout and system font fallbacks; pages use Unicode/Streamlit icons. The archive inventory’s visible image assets are the six held output charts. No standalone font/logo file or external font import is evidenced in the checked application code. | Confirm chart provenance and any Streamlit/UI component asset terms through the dependency inventory. Confirm there are no other bundled assets outside the reviewed archive inventory. Do not infer project ownership of third-party glyphs or dependency assets. |
| Dataset and attribution notices | `LICENSE_MATRIX.md`, dataset registry and dataset/methodology documents record dataset-specific licenses and citations. | Notices must be artifact-specific and compatible with the final distribution context, including CC BY-NC-SA non-commercial and ShareAlike conditions, per-track FMA terms, and MagnaTagATune source/attribution requirements. Obtain license-owner review where local source terms are incomplete. |

## 7. Release Blocker Matrix

Statuses are evidence-based; reviewing a file alone does not resolve a blocker.

| ID | Blocker | Severity | Evidence available | Missing evidence | Required action / closure condition | Owner decision | Release impact | Status |
|---|---|---|---|---|---|---|---|---|
| RB-01 | Redistribution status of the 19 held entries is not established | Critical | Exact inventory and source categories in the prior disposition; local dataset/license matrix and audit reports | Permission/interpretation for each artifact type, lineage, attribution/ShareAlike obligations, intended public/commercial scope | For every entry, provide file-level source/hash, transformation and generator record; obtain appropriate rights-holder/legal review or exclude it; include notices where required | Decide public scope and approve retained artifacts; dataset/license owner to confirm uncertain terms | Do not publish any of the 19 until cleared or excluded | OPEN |
| RB-02 | `36,367` usable-track count is not reproducibly reconciled | High | 12/05 manifest; adapter’s eligible-plus-nonempty-genre filter; 11/28 audit counts | Exact source snapshot/hash and count after each filter; explanation for 297-row difference | Recompute from the source snapshot identified by hash, record filter-stage counts and generation time, and correct the semantic label only after review | Owner accepts the reconciled population and public wording | Avoids releasing inconsistent, misleading count claims | OPEN |
| RB-03 | 77 internal-only entries are included in the audited archive | High | Prior report enumerates all 77 and identifies internal/local/workflow/generated content | Owner decision on any sanitized public summaries; final exclusion list for release | Exclude all 77 as-is or submit individually sanitized items for review; audit paths/identifiers and validate generated claims | Approve whether any sanitized material may be public | Current archive is not release-ready as-is | OPEN |
| RB-04 | No project software license is declared | Critical | Root `LICENSE` absent; README has no project-code license grant | Project license choice, scope and compatibility with bundled data/content | Project owner chooses a license; add the chosen license and scope to the eventual release after approval | **OWNER DECISION REQUIRED** | Public redistribution rights in project-authored code cannot be certified | OWNER DECISION REQUIRED |
| RB-05 | Third-party dependency and asset notices are incomplete | High | Dependency manifests list packages/versions; theme uses CSS/system font fallbacks; no standalone font/logo evidenced in reviewed app code | Version-specific direct/transitive license inventory, required notices, complete asset provenance | Generate/review SBOM and notices from the exact release environment; document asset sources and include required notices | Owner approves any bundled third-party items and notice strategy | Cannot certify third-party compliance | OPEN |
| RB-06 | Packaging inclusion rules do not provide content/license clearance | High | Prior disposition says packaging uses path/extension heuristics and does not check provenance, license, embedded identifiers or internal-report status; `scripts/package_release.py` is already modified in the initial worktree | Approved final packaging policy and reviewed source diff; content allowlist/exclusion verification on a release candidate | Review packaging changes on an approved clean source state; require explicit content policy, build only after authorization, then repeat archive inventory/license audit | Owner approves packaging policy and release candidate | Do not rebuild or publish under this audit; existing ZIP’s integrity does not clear its contents | OPEN |
| RB-07 | Report and manifest claims use different populations/times and one backup count conflict | Medium | 11/28 report/provenance fields vs 12/05 manifests; MagnaTagATune manifest says 230 artists while registry/documentation says 270 | Source-level reconciliation and approved wording for MTG and backup dataset summaries | Trace all figures to the hashed source snapshot and filter; resolve the MagnaTagATune artist count; review claims in every retained public artifact | Owner approves corrected public claims | Public docs may otherwise overstate verification or misstate dataset counts | OPEN |

## 8. Required Owner Decisions

1. Define intended release context: non-commercial research-only, commercial,
   or another scope. Public availability alone does not answer the NC condition.
2. Select the project-authored software license; no license is selected here.
3. Decide whether each of the 19 held artifacts should be excluded or submitted
   for artifact-specific review. For MTG-derived items, obtain a documented
   decision on aggregate statistics, labels, identifiers and hashes under the
   metadata license and any applicable source-record terms.
4. Confirm attribution, ShareAlike and non-commercial obligations for
   MTG-Jamendo, MagnaTagATune and FMA-derived materials; confirm per-track FMA
   filtering and no prohibited Echo Nest/Spotify-derived content.
5. Decide whether to retain any sanitized internal audit or workflow summary;
   the 77 listed files should otherwise remain internal and be excluded.
6. Approve an SBOM/third-party notices process and confirm the provenance of
   any shipped visual assets.
7. Approve the count reconciliation and final public wording after the
   36,367/36,664 difference and MagnaTagATune artist-count mismatch are
   resolved.
8. Approve the packaging policy and a fresh content audit of a release
   candidate created from a clean, authorized source state.

## 9. Release Readiness Criteria

Release review should not proceed until all of the following are true:

- The project owner has chosen and included an applicable software license.
- Every retained dataset-derived artifact has documented source, version/hash,
  transformation, creation time, license basis and required attribution.
- The 19 held entries are individually cleared or excluded; all 77 internal
  entries are excluded as-is unless separately sanitized and approved.
- Count definitions and source snapshots are reconciled, including the
  36,367-row result and the MagnaTagATune artist count.
- Third-party direct/transitive dependency licenses, notices and asset origins
  are reviewed for the exact release dependency set.
- The release package is produced only from an approved clean source state
  under reviewed inclusion rules, then independently inventoried for raw,
  derived, restricted, internal and sensitive content.
- A new checksum/CRC/integrity check is recorded for the authorized candidate;
  passing integrity checks are treated separately from permission clearance.

## 10. Final Verdict

**`INCONCLUSIVE — EVIDENCE INSUFFICIENT`**

No affirmative evidence from this local review establishes a specific
prohibited redistribution, so this plan does not conclude a confirmed
violation. However, the 19 held files lack artifact-specific clearance, the
77 internal-only files are unsuitable for release as-is, the 36,367 count is
not reproducibly reconciled, and the project has no declared software license
or complete third-party notice evidence. The current archive is therefore not
ready for release review or release.

This plan does not initiate Phase 2B, run packaging, change the ZIP/checksum,
or alter any existing source, test, dataset, export or report.

## Final Read-Only Verification

- Branch and HEAD remain `phase-8-accuracy-reliability` /
  `73f7ac27ff444595f909bdb3351f3645da25230a`.
- Final ZIP size and SHA-256 remain 1,500,082 bytes and
  `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`,
  identical to the initial baseline.
- Final checksum-file content and last-write time remain identical to the
  initial baseline. ZIP last-write time also remains identical.
- Initial CRC validation passed for all 273 entries. Since the final ZIP hash
  is byte-for-byte identical to the validated initial archive, its CRC result
  remains applicable.
- `git diff --check` reported no whitespace errors; Git emitted only existing
  LF-to-CRLF working-copy warnings.
- Existing dirty files remain present. The only file created by this task is
  `reports/multisource/phase-2a/PHASE_2A2_RELEASE_BLOCKER_RESOLUTION_PLAN.md`,
  within the already-untracked `reports/multisource/` directory.

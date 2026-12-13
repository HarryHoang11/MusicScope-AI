# Phase 2A.4 — Release Checklist Correctness Audit

## Scope and evidence standard

Read-only review of the current release evidence, archive disposition, count lineage, dependency inventory, UI assets, and the checked-in release-packaging implementation. This report does not grant rights, approve a release, or replace legal review.

The ten checks below are an audit checklist assembled from the recorded release criteria and prior Phase 2A reports. They are not represented as a verbatim copy of an unavailable external checklist. Each conclusion is limited to the inspected local evidence.

## Findings

| # | Checklist claim / control | Evidence observed | Assessment |
|---:|---|---|---|
| 1 | The archive does not contain raw audio. | Current ZIP has 273 entries and zero members with common audio extensions (`wav`, `mp3`, `flac`, `ogg`, `m4a`, `aac`, `opus`). Prior manifests also report no audio downloaded/decoded. | **SUPPORTED for this archive and those extensions.** This does not resolve rights in metadata or derived outputs. |
| 2 | The archive contains no real trained-model result or verified model weights. | Prior release audits state no real audio/model evaluation was performed; the model-evaluation report is internal-only. | **SUPPORTED by the reviewed local records**, not an assertion about future artifacts. |
| 3 | Dataset-derived manifests are safe to redistribute because they contain only summaries. | Three manifests are classified `HOLD_LICENSE`; aggregate/metadata-only content can still be subject to license terms and provenance obligations. | **NOT ESTABLISHED.** Aggregation does not establish redistribution permission. |
| 4 | All held entries are excluded from the package. | The archive contains all 19 entries classified `HOLD_LICENSE` or `HOLD_PROVENANCE` in the Phase 2A.3 manifest. | **FALSE for the current archive.** Rights/provenance disposition is open for every listed item. |
| 5 | Internal-only material is excluded from the package. | The archive contains 77 entries classified `EXCLUDE_INTERNAL`, including audit reports, workflow state, planning documents, and generated status reports. | **FALSE for the current archive.** Exclude these from any public candidate unless an item receives a separately reviewed disposition. |
| 6 | ZIP integrity and checksum are valid. | Current archive SHA-256 matches `dist/MusicScope_AI_SHA256.txt`; current archive has 273 entries and no duplicate names. A prior `ZipFile.testzip()` result was PASS; unchanged archive SHA means the bytes remain identical to that checked archive. | **SUPPORTED for byte identity and the recorded CRC run.** CRC was not rerun in this phase because the previously used Python launcher was inaccessible; no packaging command was run. |
| 7 | The reported MTG-Jamendo counts are inconsistent or unexplained. | Read-only reproduction against hash-identified local inputs accounts for 55,609 clean-tag rows, 55,701 license rows, 36,728 eligible license rows, 36,664 eligible rows intersecting the clean-tag catalog, and 36,367 eligible rows with genre tags. | **PARTLY RESOLVED.** The 297-record difference is accounted for by the non-empty genre-tag filter. The independent 55,701 full raw-metadata population remains unrecounted because that source snapshot is absent. See the count report. |
| 8 | Internal `ELIGIBLE` labels mean the corresponding data artifacts may be redistributed. | The project filter labels several CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA license records eligible for its research/pilot use. It is not an artifact-level distribution grant. | **NOT ESTABLISHED.** Artifact-specific terms, notices, attribution, NC/SA obligations, and rights-holder permissions remain to be reviewed. |
| 9 | Software and third-party package licensing is cleared. | No root `LICENSE` exists and the README contains no software-license statement. The 104-package inventory has 38 locally evidenced rows, 66 requiring review, and zero `UNKNOWN` under its narrow metadata rule; none of those statuses constitutes legal clearance. | **NOT ESTABLISHED.** Project-owner decision and package/asset review remain open. |
| 10 | The packaging process prevents unapproved files from entering a release. | The current script recursively selects files using broad inclusion/exclusion logic, has no approval-bound allowlist or required license/lineage/attribution checks, and writes the archive/checksum before post-build integrity checks. | **NOT ESTABLISHED.** It does not enforce the proposed fail-closed release gate. |

## Absolute-path and disclosure scan

Prior Phase 2A.1 records 36 text entries with Windows absolute-path matches (three with a user-profile component). Later read-only scans used different populations/patterns: one reported 49 path-bearing entries among the 96 held/internal entries; a broader current scan reported 55 matches among 245 text members, including seven provisional public-candidate members. The 49-versus-48 held/internal subset count also varies between scan runs. The exact earlier regex and matching rule were not preserved, so these counts are **not directly comparable and remain unresolved**. Do not treat a regex match as proof that every hit is an actual environment disclosure; manually classify matches without printing path values.

The seven provisional public-candidate members flagged by the broader scan are:

- `notebooks/02_audio_feature_analysis.ipynb`
- `notebooks/03_statistical_analysis.ipynb`
- `notebooks/04_clustering_and_pca.ipynb`
- `notebooks/05_genre_classification.ipynb`
- `scripts/build_notebooks.py`
- `src/ingestion/licenses.py`
- `src/services/research_report_generator.py`

These are potential content findings, not permission to change source. No matched path values are reproduced here. They require a redacted/manual review before release. The broader scan found three user-profile-bearing text members, but the prior and current scan counts do not establish that no other path forms exist.

## Release consequence

The current archive is not a release candidate: it physically includes 19 held and 77 internal-only entries. Rights and owner decisions remain open, dependency/UI asset obligations are not cleared, and the packaging implementation does not enforce the proposed controls. Verdict: **INCONCLUSIVE — EVIDENCE INSUFFICIENT**.

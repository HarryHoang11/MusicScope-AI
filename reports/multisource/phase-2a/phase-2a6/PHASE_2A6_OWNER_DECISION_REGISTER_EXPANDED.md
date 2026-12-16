# Phase 2A.6 — Expanded Owner Decision Register

## Decision rule

No decision below is approved by this audit. `PENDING_OWNER_DECISION` means no actual owner/rightsholder approval exists in the reviewed evidence. Responsible roles are role descriptions, not invented names.

## OD-01 — MTG-Jamendo redistribution rights

- **Decision required:** May any held manifest, chart, table, notebook output, report, or other MTG-derived artifact be redistributed, and under which track/artifact terms?
- **Evidence available:** Local MTG manifest and license CSV, reproduced count stages, CC BY-NC-SA and per-track audio claims, exact held-member hashes.
- **Evidence missing:** Authoritative source/license terms, artifact-specific redistribution basis, per-track permissions, complete attribution/NC/SA obligations, exact source-to-output lineage.
- **Responsible owner role:** Project owner with qualified rights review.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** All MTG-derived HOLD artifacts remain excluded; release rights remain blocked.

## OD-02 — FMA redistribution rights

- **Decision required:** May FMA metadata, derivative artifacts, or FMA-related outputs be redistributed, and may any FMA audio be included?
- **Evidence available:** FMA metadata archive and `tracks.csv` hashes; project documentation claims CC BY 4.0 metadata and separate track audio terms.
- **Evidence missing:** Authoritative field/metadata license scope, complete snapshot provenance, track-level audio rights, attribution and derivative lineage.
- **Responsible owner role:** Project owner with qualified rights review.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** FMA-derived metadata and audio remain release-ineligible pending rights review.

## OD-03 — MagnaTagATune rights and artist count

- **Decision required:** Which MagnaTagATune terms govern redistribution; how should the 230-versus-270 artist-count conflict be resolved; may metadata, CSV, or audio-derived artifacts be distributed?
- **Evidence available:** Local manifest, annotations/clip metadata hashes, registry research-only statement, `LICENSE_MATRIX.md` CC BY-NC-SA/Audio+CSV claim, local README 270-artist claim.
- **Evidence missing:** Primary authoritative terms and artist-count snapshot/definition.
- **Responsible owner role:** Project owner with qualified rights review.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** MagnaTagATune remain `HOLD_LICENSE`; related derived output stays excluded.

## OD-04 — MusicScope AI source-code license

- **Decision required:** Whether project-authored source code receives a public software license, and if so which license/scope/notice policy applies.
- **Evidence available:** No root `LICENSE`; README contains no clear project software-license grant.
- **Evidence missing:** Owner authorization, ownership confirmation, selected license, notice/copyright policy and third-party compatibility review.
- **Responsible owner role:** Project owner.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** Public source redistribution and release packaging of project-authored code remain unapproved.

## OD-05 — Dependency distribution clearance

- **Decision required:** May each unresolved dependency be distributed in the intended application form, with the required license/notice/source obligations?
- **Evidence available:** 104 locked package rows, 38 narrow `VERIFIED`, 66 `NEEDS_REVIEW`, 85 unresolved parent relationships, 0 `UNKNOWN` at prior inventory state.
- **Evidence missing:** Exact dependency graph, full license texts, notice/copyright/source-offer evidence, package-to-bundle mapping and qualified compatibility review.
- **Responsible owner role:** Project owner with qualified software-license review.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** 66 review packages and unresolved transitive relationships prevent dependency clearance.

## OD-06 — Bundled frontend asset clearance

- **Decision required:** May the Streamlit and other dependency-bundled frontend, font, icon, image, JavaScript, CSS, HTML, SVG, JSON and GIF assets be redistributed in the release package?
- **Evidence available:** Streamlit 1.67.0 metadata declares Apache-2.0; local bundle has 317 `.js`, 26 `.woff2`, 10 `.png`, 3 `.css`, plus other asset types.
- **Evidence missing:** Upstream asset-level provenance, complete notices/license texts, exact bundle-to-release mapping and notice disposition.
- **Responsible owner role:** Project owner with qualified software-license and UI asset review.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** UI/dependency assets remain excluded or unapproved for public packaging.

## OD-07 — Derived research artifact redistribution

- **Decision required:** May the held notebook, six charts, three reports, provenance JSON and four aggregate tables be redistributed, or must they remain held/excluded?
- **Evidence available:** Exact held-member hashes and partial source family/count evidence.
- **Evidence missing:** Complete source-snapshot/generator/transform lineage, artifact-specific rights and attribution, and disclosure review.
- **Responsible owner role:** Project owner with scientific and rights review.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** All 19 HOLD entries remain release-ineligible.

## OD-08 — Cross-split duplicate-hash disposition

- **Decision required:** How should 25 cross-split duplicate-hash groups affecting 62 IDs overall (60 in the genre subset) be disposed of, and must splits be rerun or revised?
- **Evidence available:** Stored audit JSON and split implementation; 25 groups and 62/60 affected counts; train/test and train/validation sample occurrences.
- **Evidence missing:** Original split TSV and checksum map, upstream audio snapshot, model/evaluation binding, scientific disposition of reproducible duplicate-hash impact.
- **Responsible owner role:** Project owner with scientific-review input.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** Scientific-integrity evidence for evaluation contamination remains insufficient and split-audit HOLD remains active.

## OD-09 — Release scope and disclosure approval

- **Decision required:** Which internal, audit, operational, environment-disclosure, planning, and local-path-bearing files may be published, and what sanitized release scope is authorized?
- **Evidence available:** 77 INTERNAL_ONLY entries; full archive disclosure scan; 201 path/category matches; no credential pattern match under the documented rule set.
- **Evidence missing:** Owner approval for permanent exclusion/publication/sanitization, disclosure policy, and review of four internal reports containing user-profile components.
- **Responsible owner role:** Project owner.
- **Status:** `PENDING_OWNER_DECISION`
- **Consequence if unresolved:** 77 internal entries remain excluded and release scope is not authorized.

## Decision status summary

| Decision | Status |
|---|---|
| OD-01 MTG rights | PENDING_OWNER_DECISION |
| OD-02 FMA rights | PENDING_OWNER_DECISION |
| OD-03 Magna rights/count | PENDING_OWNER_DECISION |
| OD-04 Software license | PENDING_OWNER_DECISION |
| OD-05 Dependencies | PENDING_OWNER_DECISION |
| OD-06 UI assets | PENDING_OWNER_DECISION |
| OD-07 Derived research artifacts | PENDING_OWNER_DECISION |
| OD-08 Split duplicate hashes | PENDING_OWNER_DECISION |
| OD-09 Release scope/disclosure | PENDING_OWNER_DECISION |

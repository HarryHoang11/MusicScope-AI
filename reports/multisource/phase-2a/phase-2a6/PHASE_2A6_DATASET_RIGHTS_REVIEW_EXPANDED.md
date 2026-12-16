# Phase 2A.6 — Expanded Dataset Rights and Provenance Review

## Scope

Read-only review of local manifests, registry files, license records, MTG/FMA/Magna metadata, prior Phase 2A.5 evidence, and existing Phase 2A.6 reports. No network lookup or dataset download was performed. No local value is treated as a redistribution grant.

## MTG-Jamendo

| Item | Local evidence | Classification |
|---|---|---|
| Manifest | `data/manifests/mtg_jamendo_manifest.json`, SHA-256 `6b25c161ef9ed1a74229ac14116d6e923b4a274492ec62b3af5b536dad795271`, timestamp `2026-12-05T09:01:01.870640Z` | PARTIALLY VERIFIED |
| Metadata source | Clean-tags TSV SHA-256 `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | PARTIALLY VERIFIED |
| License source | `data/manifests/audio_licenses.csv`, SHA-256 `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d` | PARTIALLY VERIFIED |
| Metadata catalog | `data/metadata/metadata_catalog.parquet`, SHA-256 `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de` | VERIFIED as local file identity |
| Original source URL | Not independently established by the reviewed local manifest; project evidence references the dataset commit rather than a verified redistributable source record | UNRESOLVED |

### Count reconciliation

| Reported count | Reconciled meaning | Status |
|---:|---|---|
| 55,609 | Clean-tags TSV unique/valid metadata records | VERIFIED locally |
| 55,701 | Current license CSV record population | VERIFIED as local license-record count; full raw metadata population not independently established |
| 36,728 | License rows classified `ELIGIBLE` by the project filter | VERIFIED as a local classification; no rights grant |
| 36,664 | Eligible license IDs intersecting the 55,609-record clean-tags catalog | VERIFIED locally |
| 36,367 | Catalog-intersecting eligible records with non-empty genre tags | VERIFIED locally |
| 297 | `36,664 - 36,367`: eligible catalog intersections missing genre tags | VERIFIED as the local filter-stage difference |
| 64 | `36,728 - 36,664`: eligible license IDs outside the clean-tags catalog | VERIFIED as a count difference; not evidence of missing rights |

The 297 difference is a missing-genre filter difference, not a license contradiction. The 64 difference is membership outside the clean-tags catalog, not evidence of another license population or redistribution right.

### Rights and derivative provenance

- Metadata and audio are not equivalent rights scopes. The manifest reports metadata available and audio unavailable.
- Local project documentation says metadata is CC BY-NC-SA 4.0 and audio terms vary per track, but the evidence does not establish rights for a particular chart, table, notebook, report, or model artifact.
- Commercial redistribution, derivative redistribution, attribution, NonCommercial and ShareAlike obligations remain owner/rightsholder decisions.
- The six charts, four tables, notebook, provenance JSON and research reports are held separately in the original disposition ledger because their exact source-to-transform-to-generator lineage and artifact-specific terms are incomplete.
- Classification: `UNRESOLVED — PRIMARY EVIDENCE REQUIRED` for redistribution rights.

## FMA

| Item | Local evidence | Classification |
|---|---|---|
| Manifest | `data/manifests/fma_small_manifest.json`, SHA-256 `5a303562d2e4a10ab2b8fc61c504bb529f6e6473d3e4b03fdc98922f8e4443c0`, timestamp `2026-12-05T09:03:02.054475Z` | PARTIALLY VERIFIED |
| Metadata archive | `fma_metadata.zip`, SHA-1 `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`, matches the recorded official SHA-1 | VERIFIED locally |
| Metadata tracks | `tracks.csv`, SHA-256 `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b`; 8,000 metadata/usable tracks, 2,309 artists | VERIFIED locally |
| Audio | `fma_small.zip` absent; manifest reports zero available audio files | VERIFIED from local manifest only |
| Metadata license | Project documentation describes metadata as CC BY 4.0 | PARTIALLY VERIFIED |
| Audio license | Per-track audio rights differ and audio is not present | UNRESOLVED |

FMA metadata CC BY 4.0 does not by itself establish rights for downstream transformations, charts, reports, or bundled audio. Attribution conditions and exact field/transform scope require primary evidence. Audio redistribution remains unresolved and separate from metadata rights.

## MagnaTagATune

| Item | Local evidence | Classification |
|---|---|---|
| Manifest | `data/manifests/magnatagatune_manifest.json`, SHA-256 `4b4b1fbaa19054ef38a5b0fbdf103a7b67006116b246ebbf9303d3c195f5d48f` | PARTIALLY VERIFIED |
| Annotations | SHA-256 `99b94e95825d4fa576386a5367b9c96e0ec636e9f9c240aceb492f4728f68c3c` | VERIFIED as local file identity |
| Clip information | SHA-256 `cb6108a10d3a91f0bfd7d2fbec2382559d15f20c8d28093f14e12162a47a3e78` | VERIFIED as local file identity |
| Rights conflict | Registry states research-only; `LICENSE_MATRIX.md` states CC BY-NC-SA 3.0 and “Audio + CSVs OK” | UNRESOLVED |
| Artist count conflict | Manifest reports 230; README/local documentation reports 270 | UNRESOLVED |
| Audio | Audio/archive is absent | UNRESOLVED |

The conflict and count discrepancy must not be resolved by choosing the more permissive statement. Primary evidence, exact scope of “Audio + CSVs OK”, artist-count definition/snapshot, and owner/rightsholder disposition are required.

## Derived-artifact lineages

Existing evidence identifies source families and exact held-member hashes, but no complete source-to-transform-to-generator chain was established for every held artifact. The 19 HOLD entries remain not release-eligible. In particular:

- `notebooks/01_dataset_exploration.ipynb` needs cell/source lineage and cached-output provenance.
- Six MTG-derived charts, three derived reports, one provenance JSON and four aggregate CSV tables need exact input/generator and artifact-license lineage.
- `outputs/charts/04_license_distribution.png` and `outputs/tables/verified_license_distribution.csv` additionally need correction or explicit disposition of the misleading NC/SA/ND grouping.
- Split audit lineage is separately unresolved under the scientific-integrity finding.

## Closure status

| Dataset/artifact family | Rights status | Owner decision |
|---|---|---|
| MTG-Jamendo metadata/count stages | PARTIALLY VERIFIED | PENDING_OWNER_DECISION for redistribution and derived artifacts |
| MTG-Jamendo audio | UNRESOLVED | PENDING_OWNER_DECISION; audio is absent locally |
| FMA metadata | PARTIALLY VERIFIED | PENDING_OWNER_DECISION for scope and derived artifacts |
| FMA audio | UNRESOLVED | PENDING_OWNER_DECISION |
| MagnaTagATune | UNRESOLVED — PRIMARY EVIDENCE REQUIRED | PENDING_OWNER_DECISION |
| Held derived artifacts | UNRESOLVED | PENDING_OWNER_DECISION |

## Evidence sources

- `reports/multisource/phase-2a/phase-2a5/PHASE_2A5_DATASET_RIGHTS_PROVENANCE.md`
- `reports/multisource/phase-2a/phase-2a5/PHASE_2A5_OWNER_DISPOSITION.md`
- `reports/multisource/phase-2a/phase-2a5/PHASE_2A5_EVIDENCE_REGISTER.md`
- `data/manifests/mtg_jamendo_manifest.json`
- `data/manifests/fma_small_manifest.json`
- `data/manifests/magnatagatune_manifest.json`

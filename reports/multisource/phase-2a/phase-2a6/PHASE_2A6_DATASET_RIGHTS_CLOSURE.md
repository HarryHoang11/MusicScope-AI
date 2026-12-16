# Phase 2A.6 — Dataset Rights and Provenance Closure

## Scope and method

Read-only review of the local MTG-Jamendo, FMA Small and MagnaTagATune manifests, source metadata, registry/card/license statements, Phase 2A.5 evidence, and available local split/hash inputs. No network, external API, dataset download, legal conclusion, or owner approval was used. File hashes below identify local bytes only; they do not prove upstream authenticity or redistribution rights.

Status terms: `VERIFIED` means a local fact was directly observed; `PARTIALLY_VERIFIED` means local identity or one stage is supported but the full lineage is not; `UNRESOLVED` means material evidence is absent or conflicting; `PENDING_OWNER_DECISION` means no authorized decision was supplied.

## MTG-Jamendo

The local manifest records a source commit `cafd8e20c265ed84f1e61f1c875327971f43a62f` and timestamp `2026-12-05T09:01:01.870640Z`. This is a repository claim, not an independently authenticated upstream snapshot. The local metadata manifest identifies the following inputs:

| Input | Size | SHA-256 | What it establishes |
|---|---:|---|---|
| `data/raw/metadata/data/raw_30s_cleantags_50artists.tsv` | 7,807,534 | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | Local 55,609-row filtered clean-tags table |
| `data/manifests/audio_licenses.csv` | 16,231,481 | `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d` | Local per-track license-record table |
| `data/metadata/metadata_catalog.parquet` | 2,860,556 | `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de` | Local metadata catalog snapshot |
| `data/raw/metadata/audio_licenses.txt` | 12,686,550 | `c207c476d1714dfc9061f5ae9f2047c0490bfaa5d861dc090acc786508948933` | Local source-format license evidence; 167,103 physical lines, consistent with 55,701 three-line records |

The stages have different definitions and are not interchangeable:

| Count | Definition and local source | Result |
|---:|---|---|
| 55,701 | License records in `audio_licenses.txt` / `audio_licenses.csv`; the CSV has unique license-record IDs/paths according to the prior local reconciliation | Locally observed record count; not independently authenticated upstream |
| 55,701 | Separately claimed full raw metadata population (`raw_30s.tsv`) and synonym-collapsed clean-tags population in `DATASET_CARD.md` | `UNRESOLVED`: the cited full `raw_30s.tsv` snapshot is not present locally, so this metadata population and membership cannot be recounted |
| 55,609 | Unique rows in the available `raw_30s_cleantags_50artists.tsv`, with the 50-distinct-artists tag filter | `PARTIALLY_VERIFIED`: file identity is hashed and the row count was reproduced in the prior local reconciliation; this run could not re-execute project Python |
| 36,728 | License rows classified eligible by the local rule for CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA; ND/other are not in that allowlist | Local code classification only; **not** a redistribution grant or legal eligibility decision |
| 36,664 | Locally eligible license IDs intersecting the 55,609-row clean-tags catalog | Prior local reconciliation reports this intersection as reproduced; membership is not an upstream rights decision |
| 36,367 | Intersecting eligible rows with non-empty genre tags, used for `track_count_usable` | Prior local reconciliation reports this stage as reproduced |

The 297 difference (`36,664 - 36,367`) is the reported eligible catalog intersection without genre tags. The 64 difference (`36,728 - 36,664`) is the reported set of eligible license IDs outside the clean-tags catalog. Neither difference is evidence of an error or of permission. Equal totals of 55,701 license rows and a separately claimed 55,701 raw-metadata population do not establish equal membership.

Local project documents state that metadata is CC BY-NC-SA 4.0 and that audio is governed by separate per-track terms. This review did not find authoritative evidence establishing the license scope for each metadata field or allowing redistribution of the manifests, derived tables, reports, charts, or other aggregates. Attribution, NonCommercial, and ShareAlike obligations must be considered for each artifact and lineage. Keep the MTG manifest and related artifacts on HOLD.

## FMA Small

The local manifest records `fma_metadata.zip` (358,412,441 bytes; SHA-1 `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`) and `tracks.csv` (260,414,445 bytes; SHA-256 `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b`), with 8,000 metadata/usable tracks, 2,309 artists and eight tags. The archive has 12 entries; no license/notice/readme-named entry was found in that archive. The local 256-byte `data/backup/fma/metadata/fma_metadata/README.txt` has SHA-256 `32d0af1734d3f4367c50120dc1c6f981fce9c57aaa5472de59d79a665767c4bd` and describes artist-level MP3 terms; it does not establish a CC BY 4.0 grant for all metadata fields or derived outputs. The audio archive `fma_small.zip` is not present locally.

The project card and license matrix claim CC BY 4.0 for metadata and separately describe per-track audio terms. The local evidence does not establish the scope of the metadata grant, whether each field/output is covered, attribution obligations for each derived artifact, or redistribution permission. Metadata snapshot identity is `PARTIALLY_VERIFIED`; applicable metadata rights and release eligibility remain `UNRESOLVED`. Do not infer metadata rights from audio terms, or audio rights from metadata terms. Keep the FMA manifest on HOLD.

## MagnaTagATune

Local metadata files:

| Input | Size | SHA-256 |
|---|---:|---|
| `data/backup/magnatagatune/metadata/annotations_final.csv` | 21,517,373 | `99b94e95825d4fa576386a5367b9c96e0ec636e9f9c240aceb492f4728f68c3c` |
| `data/backup/magnatagatune/metadata/clip_info_final.csv` | 8,608,397 | `cb6108a10d3a91f0bfd7d2fbec2382559d15f20c8d28093f14e12162a47a3e78` |

The manifest records 25,863 metadata records, 21,642 usable records, 188 tags and 230 artists. The README claims 270 artists. The local registry describes the dataset as academic research; `reports/multisource/LICENSE_MATRIX.md` instead asserts CC BY-NC-SA 3.0 and says “Audio + CSVs OK.” These contradictions are verified as local statements; none is authoritative proof of rights. No local audio archive or authoritative license instrument resolving the conflict was found. Artist-count scope and snapshot definition also remain unresolved. Keep the MagnaTagATune manifest and related artifacts on HOLD; do not choose the more permissive claim.

## Artifact-level lineage and disposition

The local manifests and hashes identify some inputs, but they do not consistently bind every chart, CSV, notebook output, or report to exact source snapshots, generator versions, transformation parameters, and attribution text. `ELIGIBLE`, a local license category, an artist count, a source hash, or an aggregate count is not redistribution permission.

All 19 entries remain `HOLD_LICENSE` or `HOLD_PROVENANCE`; all release eligibility remains `NO`. No source artifact was edited and no output was reclassified. Required closure is authoritative artifact-relevant rights evidence, reproducible input/generator lineage, correct attribution and any applicable NC/SA obligations, and a recorded owner/rightsholder decision. This report is not legal advice or legal approval.

## Evidence status

| Finding | Status | Closure condition |
|---|---|---|
| MTG local hashes and staged count definitions | `PARTIALLY_VERIFIED` | Reproduce using the exact project environment and bind each count/output to source and generator hashes |
| Separate 55,701 full raw metadata population | `UNRESOLVED` | Recover the precise raw snapshot and reproduce its membership/count |
| MTG metadata/audio rights and aggregate redistribution | `UNRESOLVED` | Authoritative scope and artifact-specific rights/notice review |
| FMA local metadata snapshot | `PARTIALLY_VERIFIED` | Authenticate snapshot provenance and field scope |
| FMA metadata CC BY 4.0 scope and outputs | `UNRESOLVED` | Authoritative terms, attribution, and artifact-specific review |
| Magna license and artist-count contradiction | `UNRESOLVED` | Authoritative terms and a defined, reproducible artist-count population |
| Owner disposition for held items | `PENDING_OWNER_DECISION` | Written decision by the authorized owner after evidence review |

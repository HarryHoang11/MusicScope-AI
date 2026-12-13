# Phase 2A.5 — Dataset Rights and Provenance

## Scope and evidence standard

Read-only review of local manifests, project registry/docs, the MTG adapter and license parser, available metadata snapshots, and Phase 2A.4 reconciliation. No external authority was consulted, no dataset was downloaded, and no legal conclusion or redistribution permission is asserted. `ELIGIBLE`, `VERIFIED`, and matching local hashes are project/evidence labels, not rights clearance.

## Dataset evidence

| Dataset / artifact | Locally available evidence | Rights/provenance interpretation | Status and closure evidence |
|---|---|---|---|
| MTG-Jamendo metadata and license records | Manifest timestamp `2026-12-05T09:01:01.870640Z`; local-reported source commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`. Clean-tags TSV SHA-256 `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56`; license CSV `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d`; metadata catalog `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de`. Counts reproduced in Phase 2A.4. | Local documents claim metadata CC BY-NC-SA 4.0; audio has separate per-track terms. This review did not independently verify upstream rights or whether a particular aggregate/derived artifact may be redistributed. NC, SA and attribution obligations remain to be assessed for each output. | Count lineage PARTIALLY VERIFIED; rights and redistribution UNRESOLVED. Need authoritative terms, source snapshot authority, generator/input lineage for each output, required notices, and owner/rightsholder decision. |
| FMA Small metadata | Manifest records `fma_metadata.zip` SHA-1 `f0df49ffe5f2a6008d7dc83c6915b31835dfe733` and local `tracks.csv` SHA-256 `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b`; 8,000 metadata/usable tracks, 2,309 artists, eight tags; audio absent. Manifest verification timestamp is `2026-12-05T09:03:02.054475Z`. | Local project documents claim CC BY 4.0 for metadata and separate track-level audio terms. The available manifest identifies a local snapshot/hash but does not establish that CC BY 4.0 applies to every field or derived artifact; audio is not included. | Snapshot identity PARTIALLY VERIFIED; metadata license scope and redistribution UNRESOLVED. Need authoritative license scope, snapshot provenance, field/transform lineage, attribution and owner decision. |
| MagnaTagATune metadata | `annotations_final.csv` SHA-256 `99b94e95825d4fa576386a5367b9c96e0ec636e9f9c240aceb492f4728f68c3c`; `clip_info_final.csv` `cb6108a10d3a91f0bfd7d2fbec2382559d15f20c8d28093f14e12162a47a3e78`; manifest timestamp `2026-12-05T09:01:10.873694Z`; metadata count 25,863, usable count 21,642, manifest artist count 230, tag count 188; audio absent. | Registry describes “Magnatune / Academic Research”; local `LICENSE_MATRIX.md` asserts CC BY-NC-SA 3.0 and “Audio + CSVs OK”; README says 270 artists. These are inconsistent local claims, not authoritative clearance. NC/SA/attribution implications are unresolved; no inference is made that metadata or aggregates may be redistributed. | Hashes and the local contradiction VERIFIED as local facts; license scope, 230/270 resolution and redistribution UNRESOLVED. Keep HOLD until authoritative terms, count definitions, lineage, notices and owner/rightsholder decision are supplied. |

## MTG count reconciliation

The source reproduction described in [Phase 2A.4 Dataset Count Reconciliation](../PHASE_2A4_DATASET_COUNT_RECONCILIATION.md) was read-only. It is reproducible for the current hash-identified TSV/CSV and the project’s local filter:

| Count | Exact population/filter | Result |
|---:|---|---|
| 55,609 | Valid unique rows in the clean-tags / 50-distinct-artists-filtered metadata TSV | REPRODUCED |
| 55,701 | Current license CSV records, unique IDs/paths | REPRODUCED as license-record count. The separately claimed full raw metadata population cannot be recounted: its original `raw_30s.tsv` snapshot is absent. |
| 36,728 | License rows classified eligible by the local CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA rule | REPRODUCED as a local classification only, not permission |
| 36,664 | Locally eligible license IDs intersecting the 55,609-row clean-tags catalog | REPRODUCED |
| 36,367 | Catalog-intersecting eligible rows with non-empty genre tags, as used for `track_count_usable` | REPRODUCED |

Thus `36,664 - 36,367 = 297` records have eligible local classifications but no non-empty genre tags. This is a filter-stage difference, not evidence of a data error or a grant of rights. `36,728 - 36,664 = 64` locally eligible license IDs are outside that clean-tags catalog. Equal counts of 55,701 license rows and a separately documented raw-metadata population do not establish equal membership.

The split audit introduces a distinct unresolved population mismatch. Its recorded partition totals are 32,859 + 11,101 + 11,565 = 55,525 (84 fewer than 55,609). The genre-subset partitions total 32,572 + 11,043 + 11,479 = 55,094. The split inputs are absent from `data/splits/` (only the audit JSON and empty placeholder are present), so neither the 84-record difference nor the relationship of the 55,094 genre partitions to the 36,367 usable count can be independently reconciled. These counts describe different scopes and must not be subtracted as if equivalent.

The manifest’s source commit/timestamp and counts are locally reported. The hashes identify inspected local files; they do not prove upstream identity, source-license scope, or lawful distribution.

## Artifact lineage and derivative-rights boundary

The 19 held artifacts are itemized in the owner disposition report. Existing evidence identifies source family and some inputs, but not a complete chain for every file:

| Artifact family | Source/hash evidence | Missing lineage / rights evidence |
|---|---|---|
| Three dataset manifests | Exact archive-member SHA-256; MTG/FMA/Magna local source hashes above | Generator/version and complete transformation/input binding; authoritative scope of terms; attribution/NC/SA analysis and owner approval |
| Split audit | Exact audit SHA-256; `src/validation/splits.py` SHA-256 `4d25e6f5de18b4cf816367ddbb2d806805727fe38bdcf528c27448d9a6c2492` | Split TSVs and audio-hash input map are absent; no recorded generator revision/input hashes in audit; reproduce groups and partition total; decide whether identifier/hash disclosure is permitted |
| Notebook and six charts | Exact archive-member hashes and MTG-derived classification | Notebook cell/output lineage; chart generator versions and exact input hashes; transformation/population; artifact-specific attribution/NC/SA and owner decision |
| Provenance record and three generated reports | Exact archive-member hashes; local provenance record names a source commit and 2026-11-28 report run | Ambiguous count label, generator/input hashes for each report, reproducible claims, embedded HTML resources, attribution/rights and approval |
| Four aggregate CSV tables | Exact archive-member hashes and local license-category source counts | Generator/input hashes, filter/denominator definition, license-category correctness, and permission/notice analysis for each derived output |

No artifact is treated as PUBLIC because it is aggregate or metadata-only. Existing classifications remain `HOLD_LICENSE` or `HOLD_PROVENANCE`; no release approval was granted.

## Attribution and license-condition notes

- **CC BY** normally carries attribution conditions; it does not itself impose NC or SA.
- **CC BY-SA** carries attribution and ShareAlike conditions; it does not itself impose NC.
- **CC BY-NC** carries attribution and NonCommercial conditions; it does not itself impose SA.
- **CC BY-NC-SA** combines attribution, NonCommercial and ShareAlike conditions.
- **ND variants** have additional restrictions on sharing adapted material; the project’s local filter excludes ND categories, but that filter is not a legal conclusion.
- Metadata terms and per-track audio terms are separate. A dataset-wide metadata statement does not clear audio or downstream material.
- Whether a particular statistics table, chart, notebook output, feature or model artifact is covered, adapted, redistributable or subject to a particular notice requires artifact-specific review. This report does not determine that question.

## Required closure

1. Obtain authoritative, artifact-relevant rights terms for MTG-Jamendo, FMA and MagnaTagATune; preserve source evidence and attribution requirements.
2. Resolve MagnaTagATune’s local license-language conflict and 230/270 artist counts from an authoritative definition/snapshot.
3. Recover or formally exclude artifacts whose input/generator lineage cannot be reconstructed, especially the split audit and cached notebook/chart/report outputs.
4. Bind every retained artifact to source hash/snapshot, generator/version, transform and input hashes; document required attribution and ShareAlike/NonCommercial treatment.
5. Obtain explicit owner disposition for each of the 19 HOLD artifacts. No external research or owner approvals were performed in this phase.

**Conclusion:** Counts are reproducible for identified MTG local inputs except the independent full raw-metadata population and split-population reconciliation. Dataset rights and derived-artifact redistribution remain UNRESOLVED. Phase 2B remains BLOCKED.

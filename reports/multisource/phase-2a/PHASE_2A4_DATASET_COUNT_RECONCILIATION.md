# Phase 2A.4 — Dataset Count Reconciliation

## Summary

MTG-Jamendo count differences are reconciled for the currently present, hash-identified clean-tags TSV and license CSV. The figures describe different stages/populations; they are not competing estimates of one count. The broader full raw-metadata count of 55,701 is documented locally but cannot be independently recounted because that original full `raw_30s.tsv` snapshot is not present.

The local `ELIGIBLE` label describes the project's own research/pilot filter. It is not permission to redistribute source data, manifests, charts, tables, or reports.

## Source snapshot and reproduction evidence

The local MTG manifest records source commit `cafd8e20c265ed84f1e61f1c875327971f43a62f` and verification timestamp `2026-12-05T09:01:01.870640+00:00`. These are repository-reported provenance values, not independently fetched upstream attestations.

| Input | SHA-256 | Size |
|---|---|---:|
| `data/raw/metadata/data/raw_30s_cleantags_50artists.tsv` | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | 7,807,534 bytes |
| `data/manifests/audio_licenses.csv` | `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d` | 16,231,481 bytes |
| `data/metadata/metadata_catalog.parquet` | `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de` | 2,860,556 bytes |

Read-only PowerShell parsing of the first two files reproduced the available counts. The local Parquet catalog is identified by its recorded hash; no modification or regeneration was performed. The documented validation/eligibility logic resides in `src/ingestion/metadata.py`, `src/ingestion/licenses.py`, and `src/data/adapters/mtg_adapter.py`.

## Count-by-count result

| Count | Exact meaning | Source/time and filters | Result |
|---:|---|---|---|
| 55,609 | Valid unique rows in the clean-tags / 50-distinct-artists-filtered metadata TSV. The manifest also records 3,565 artists and 95 genre tags. | `reports/metadata_audit.md` records MTG commit above and audit/download time `2026-11-28T02:57:26.562380+00:00`; the 12/05 manifest records the matching TSV hash. Current TSV parse found 55,609 valid unique records; no duplicate IDs or malformed/unknown rows. | **REPRODUCED** for the identified clean-tags snapshot. It is not the full license list. |
| 55,701 | License CSV entries, each an ID/path license record. Local documentation also uses 55,701 for the broader pre-cleaning `raw_30s.tsv` metadata population. | `reports/license_audit.md` records audit time `2026-11-28T02:59:41.195559+00:00`; current `audio_licenses.csv` has 55,701 rows, unique IDs and paths, with no duplicates. The original full raw metadata file is absent. | License-record count: **REPRODUCED**. Full raw metadata count: **UNRESOLVED / documented only**. Equal cardinality does not prove equal populations. |
| 36,728 | Full license population marked eligible by the project filter (CC BY, CC BY-SA, CC BY-NC, CC BY-NC-SA); excludes ND, NC-ND and unknown/other cases under the documented rule. | Counted from the 55,701-row local license CSV; report audit time above. | **REPRODUCED as a local classification count**, not a redistribution grant or universal legal eligibility. |
| 36,664 | Eligible license IDs intersecting the 55,609-row clean-tags catalog. | Join by track ID and apply the same local eligibility rule. There are 92 license IDs outside the clean-tags catalog, 64 of which are eligible and 28 excluded/review. The generated `dataset_overview.md` timestamp is `2026-11-28T08:09:27.940513+00:00`; `research_provenance.json` is `2026-11-28T08:09:28.426407+00:00`. | **REPRODUCED:** 36,728 − 64 = 36,664. The field name `eligible_licenses` in provenance is ambiguous without “intersecting clean-tags catalog.” |
| 36,367 | Clean-tags records accepted by `track_count_usable`: eligible license plus non-empty `genre_tags`. | `mtg_jamendo_manifest.json` reports verification time `2026-12-05T09:01:01.870640+00:00`; the adapter applies eligibility and non-empty genre-tag filters. Current hash-identified local inputs reproduce the filter stages. | **REPRODUCED.** 36,664 − 36,367 = 297 matched, eligible catalog records with no genre tags. This is the narrower usable-record population, not an unexplained loss. |

### Reproduction sequence

1. Validate and count unique records in the exact clean-tags TSV: 55,609.
2. Count license CSV rows and unique IDs/paths: 55,701.
3. Count eligible license decisions in that CSV: 36,728.
4. Intersect eligible IDs with the clean-tags catalog: 36,664.
5. Apply the adapter's non-empty `genre_tags` condition: 36,367.
6. The 297 difference is the eligible catalog subset without genre tags.

No source or prior report was changed. The 55,701 full raw-metadata population remains unresolved independently of the reproduced 55,701 license-entry count.

## Additional dataset facts and boundaries

- Local MTG materials document metadata under CC BY-NC-SA 4.0 and audio under separate per-track terms. Attribution, non-commercial and ShareAlike obligations may apply to metadata-derived artifacts. The exact permission for each output is unresolved.
- The project uses “195 total tags” for 95 genre, 41 instrument, and 59 mood/theme categories. `tag_count=95` in the MTG manifest is genre-specific; it is not the aggregate of all three categories.
- The FMA manifest describes 8,000 tracks, 2,309 artists, eight tags, and no packaged audio. This audit did not independently reconstruct those counts from an upstream snapshot. Local documentation identifies FMA metadata as CC BY 4.0 and audio as separately licensed.
- The MagnaTagATune manifest describes 25,863 metadata tracks, 21,642 usable tracks, 230 artists, and 188 tags; a README reports 270 artists. The artist-count mismatch and authoritative artifact terms remain **UNRESOLVED**. Local registry language says research-only; the license matrix contains broader CC BY-NC-SA claims.
- The current ZIP contains no files with common audio extensions and no duplicate member names; this does not establish rights for its metadata-derived contents.

## Split audit interpretation

The local split audit reports 25 cross-split duplicate-hash groups affecting 62 IDs overall; the genre subset contains 25 groups affecting 60 IDs. ID/artist partition status is `PASS`; checksum independence is `WARNING`. A `PASS` on ID/artist partition is not a claim that audio hashes are unique across splits, and the audit itself remains `HOLD_PROVENANCE`.

## Rights conclusion

Count lineage for the current identified MTG inputs is **RESOLVED** except for the independent full raw-metadata recount. The 19 held artifacts remain unresolved for artifact-specific lineage, licensing, attribution, and permission. Count reconciliation does not authorize redistribution.

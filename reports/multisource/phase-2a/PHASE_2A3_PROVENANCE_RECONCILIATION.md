# PHASE 2A.3 — Provenance Reconciliation

## Executive summary

The five MTG-Jamendo counts are not interchangeable. The local license manifest and clean-tags metadata snapshot reproduce the reported populations and explain the 297-record difference between 36,664 and 36,367. The count lineage is therefore reconciled for these exact local inputs. This resolves a count discrepancy only; it does not grant permission to redistribute dataset-derived artifacts or establish commercial-use rights.

## Evidence and source snapshot

The local `data/manifests/mtg_jamendo_manifest.json` records upstream MTG-Jamendo source commit `cafd8e20c265ed84f1e61f1c875327971f43a62f` and `verified_at_utc` `2026-12-05T09:01:01.870640+00:00`. SHA-256 values recorded in that manifest match the local files:

| Input | SHA-256 | Size |
|---|---|---:|
| `data/raw/metadata/data/raw_30s_cleantags_50artists.tsv` | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` | 7,807,534 bytes |
| `data/manifests/audio_licenses.csv` | `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d` | 16,231,481 bytes |
| `data/metadata/metadata_catalog.parquet` | `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de` | 2,860,556 bytes |

These are local snapshot hashes, not upstream license grants. The audit timestamps below are those recorded in local reports; the reproduction in this phase used the currently present files and their matching hashes.

## Count-by-count reconciliation

| Count | Exact population and definition | Source and timestamp | Filters / deduplication | Reproduction / explanation |
|---:|---|---|---|---|
| 55,609 | Valid unique rows in the cleaned `raw_30s_cleantags_50artists.tsv` metadata population; the matching local catalog has 3,565 artists and 95 tags in the 12/05 manifest. | `reports/metadata_audit.md` records MTG commit `cafd8e20c265ed84f1e61f1c875327971f43a62f` and download/audit time `2026-11-28T02:57:26.562380+00:00`; the 12/05 manifest records the matching TSV hash and count. | This is the clean-tags / 50-distinct-artists-filtered population, not the full license list. Local audit found no duplicate track IDs or duplicate paths in the license CSV. | Reproduced by validating and counting the 55,609 rows in the exact TSV hash recorded by the manifest. The same count is the metadata-catalog population. |
| 55,701 | Rows in `audio_licenses.csv` / upstream `audio_licenses.txt`; local dataset documentation also uses 55,701 for the broader `raw_30s.tsv` metadata population before clean-tag filtering. These are different source populations that happen to have the same count in the local documentation. | `reports/license_audit.md` records audit time `2026-11-28T02:59:41.195559+00:00`; the currently present license CSV hash matches the 12/05 manifest. The broader raw metadata row count is documented in `DATASET_CARD.md`, not independently re-counted from an absent full `raw_30s.tsv` snapshot. | License entries are classified individually by license URL. The local CSV has 55,701 rows, 55,701 unique track IDs and paths, and no duplicate IDs or paths. | Reproduced directly from the local license CSV. Do not treat the documented full-metadata count and license-entry count as proof they represent identical rows. |
| 36,728 | Full-population license entries marked `ELIGIBLE` under the project's conservative policy: CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA; excludes ND, NC-ND and unrecognized/other terms. | `reports/license_audit.md` records the 2026-11-28 audit; the manifest notes `Eligible license records=36,728`. | License classification only; this does not establish artifact-specific redistribution permission or commercial-use rights. | Reproduced by counting the `ELIGIBLE` decisions in the 55,701-row license CSV: 36,728. |
| 36,664 | Eligible license records whose IDs intersect the 55,609-row clean-tags catalog. | `reports/license_audit.md`; `outputs/reports/dataset_overview.md` creation time `2026-11-28T08:09:27.940513+00:00`; `outputs/exports/research_provenance.json` creation time `2026-11-28T08:09:28.426407+00:00`. | Join by track ID between the clean-tags catalog and license records; apply the same eligible-license policy. | Reproduced as 36,728 eligible license IDs minus 64 eligible records outside the clean-tags catalog = 36,664 matched eligible records. The remaining 28 of 92 outside-catalog IDs are excluded/review. The provenance key `eligible_licenses=36664` is ambiguous without its catalog-intersection qualifier. |
| 36,367 | Usable clean-tags records accepted by `track_count_usable`: eligible license and non-empty `genre_tags`. | `data/manifests/mtg_jamendo_manifest.json`, verified `2026-12-05T09:01:01.870640+00:00`; inputs have the matching hashes above. | `src/data/adapters/mtg_adapter.py`'s `clean_only=True` filter retains `eligibility_decision == "ELIGIBLE"` and non-empty `genre_tags`; records are counted after this filter. | Reproduced from the exact current TSV and license CSV hashes using those filters. The difference is 36,664 matched eligible catalog records minus 36,367 with non-empty genre tags = 297 matched, eligible records without genre tags. This is a filter-stage difference, not evidence of accidental loss. |

### Reproduction outline

1. Validate metadata rows and unique IDs from the clean-tags TSV; confirm 55,609.
2. Count the license CSV and unique track IDs/paths; confirm 55,701 rows and no duplicate IDs or paths.
3. Count eligible license decisions; confirm 36,728.
4. Intersect eligible license IDs with the 55,609-row clean-tags population; confirm 36,664.
5. Apply the adapter's additional non-empty-`genre_tags` condition to the intersection; confirm 36,367.
6. Subtract the last two stages; confirm 297 records have an eligible license but no genre tags.

`src/ingestion/metadata.py` supplies metadata validation; `src/ingestion/licenses.py` supplies license parsing/classification; `src/data/adapters/mtg_adapter.py` supplies the usable-record filter. This description is sufficient to reproduce the count from the identified local snapshots. It is not a request to modify source code or prior reports.

## Provenance and rights limitations

- The local source commit/hash and current-input reproduction establish the count lineage for these files, not that every source record or derived statistic may be redistributed.
- The project documents MTG-Jamendo metadata as CC BY-NC-SA 4.0 and each audio item as separately licensed. Attribution, non-commercial scope and ShareAlike obligations may apply. The local `ELIGIBLE` label is an internal research/pilot filter, not an artifact-level distribution approval.
- No complete original upstream dataset snapshot or independent upstream license-owner permission was fetched during this read-only phase.
- The 55,701 full `raw_30s.tsv` metadata count is documented locally but its original full raw file is not present for a fresh local recount. It is kept distinct from the directly reproduced license CSV count.
- Existing report wording and `research_provenance.json` were not edited.

## Disposition

**Count reconciliation: RESOLVED for the current hash-identified local inputs.** The 297 rows are accounted for by the adapter's non-empty-genre filter. **Dataset-derived artifact redistribution: OPEN.** Each held artifact still needs its own lineage, license/attribution review and owner or rights-holder disposition, as applicable.

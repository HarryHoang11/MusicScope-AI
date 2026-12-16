# Phase 2A.6 — Expanded Scientific-Integrity Review

## Split-audit evidence

The stored audit is `data/splits/split_audit.json`, SHA-256 `b39a635146dcc88a41471af22a14222581fe531e7c859d099b973d62040403ad`. The implementation is `src/validation/splits.py`, SHA-256 `4d25e6f5de18b4cf816367ddbb2d806805727fe38bdcf528c27448d9a6c2492`.

The implementation uses the supplied track SHA-256 mapping and split TSVs. Equal SHA-256 values indicate matching file byte sequences under the supplied mapping; they are not proof that track IDs are identical or that model training/evaluation occurred.

| Audit finding | Result | Status |
|---|---|---|
| Original split TSV files | Not present under `data/splits/`; only `split_audit.json` and `.gitkeep` are present | UNRESOLVED |
| Official track SHA-256 map | 55,701 hashes are reported, but the original map/input binding is not present with reproducible hashes | UNRESOLVED |
| Overall duplicate-hash groups | 25 cross-split groups | PARTIALLY VERIFIED from stored JSON |
| Overall affected IDs | 62 unique track IDs | PARTIALLY VERIFIED from stored JSON |
| Genre-subset groups | 25 cross-split groups | PARTIALLY VERIFIED from stored JSON |
| Genre-subset affected IDs | 60 unique track IDs | PARTIALLY VERIFIED from stored JSON |
| Within-split duplicate hashes | 440 overall; 434 genre subset | PARTIALLY VERIFIED from stored JSON |
| Track/artist overlap | Recorded zero overlap for each train/validation/test pair | PARTIALLY VERIFIED; stored result only |
| Partition count total | 32,859 + 11,101 + 11,565 = 55,525 overall; 84 fewer than 55,609 clean-tags | UNRESOLVED |
| Genre partition total | 32,572 + 11,043 + 11,479 = 55,094 | UNRESOLVED |

The audit JSON contains ten-sample hash occurrences, including train/test and train/validation examples. The stored samples demonstrate repeated SHA-256 occurrences across partition labels, but do not identify the physical audio asset, establish upstream snapshot identity, or prove model use.

## Outcome

**`UNRESOLVED — INPUT EVIDENCE MISSING`**

The exact original TSV and checksum inputs needed to reproduce the audit are missing from `data/splits/`. Therefore the duplicate-hash finding cannot be freshly reproduced and affected-ID exposure to any model evaluation cannot be established.

## Determination matrix

| Question | Evidence | Conclusion |
|---|---|---|
| What was hashed? | `src/validation/splits.py` loads a track-relative-path/SHA-256 map and normalizes IDs | PARTIALLY VERIFIED: official audio file byte hashes are intended; upstream audio identity is not locally verified |
| Do hashes represent identical audio or metadata? | Equal SHA-256 is evidence of matching mapped byte sequences | PARTIALLY VERIFIED: exact content equivalence of mapped audio follows only if source map is authentic |
| Which split pairs are affected? | Stored samples show train/test and train/validation occurrences | PARTIALLY VERIFIED; complete pair counts require the original input reproduction |
| Same snapshot as model evaluation? | No binding to model-training inputs or evaluation logs | UNRESOLVED |
| Actual training/evaluation use? | No trained model or evaluation record established; test/report evidence is insufficient | UNRESOLVED |
| Exact duplicates or representations? | SHA-256 repeated under a track map; exact representation/encoding provenance is missing | UNRESOLVED |
| Reproducible inputs? | Audit JSON and code exist; split TSV and checksum map do not | UNRESOLVED |

No claim of model leakage is made. The finding is a plausible cross-split contamination risk requiring reproduction and model-use evidence.

## License-chart aggregation

The license chart and table combine distinct terms.

| Category | Records | Meaning distinction |
|---|---:|---|
| CC BY-NC-SA | 21,399 | Attribution, NonCommercial, ShareAlike |
| CC BY-NC-ND | 15,584 | Attribution, NonCommercial, NoDerivatives |
| CC BY-SA | 9,933 | Attribution, ShareAlike; no NC term |
| CC BY-ND | 3,303 | Attribution, NoDerivatives; no NC term |
| CC BY | 3,122 | Attribution only |
| CC BY-NC | 2,274 | Attribution, NonCommercial |
| Other | 86 | Not established as a redistributable category |

`src/ingestion/licenses.py` uses a project policy label `APPROVED_NONCOMMERCIAL_RESEARCH` for CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA. That label is not a rights grant. It misrepresents the green bucket as universally NonCommercial and combines categories with different SA/NC/ND conditions.

Current chart/table evidence:

- `outputs/charts/04_license_distribution.png`, SHA-256 `58b5ff246e0881ed3ab4d70b176f910c6dd40dc2f4ceecf0f15416004de4487d`
- `outputs/tables/verified_license_distribution.csv`, SHA-256 `aac90d222d912f6f6d45b2441cd11becfed89d36d5d2a4496ca646704a045c5d`
- `src/ingestion/licenses.py`, identified in the existing evidence register and inspected for category filtering.

Correct chart and table labeling requires authorized work outside this audit.

## Required closure

1. Recover exact split TSVs and track SHA-256 map with source hashes and generator version.
2. Rerun only in an authorized environment that permits the project implementation.
3. Bind the audit to the same snapshot and model/evaluation records.
4. For any affected model evaluation, determine whether duplicates crossed train/evaluation boundaries and document the scientific impact.
5. Correct or explicitly hold the license chart and table until NC/SA/ND categories are represented accurately.

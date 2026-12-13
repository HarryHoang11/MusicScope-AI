# Phase 2A.5 — Scientific Integrity Review

## Split audit

`data/splits/split_audit.json` records:

- Overall ID/artist partition audit status `PASS`, with zero duplicate track IDs and zero ID/artist overlaps in the recorded result.
- 55,701 audio hashes checked; 25 cross-split duplicate-hash groups affecting 62 unique track IDs.
- Genre-subset audit: 25 cross-split duplicate-hash groups affecting 60 unique IDs.
- A warning status for audio-checksum independence despite the ID/artist checks passing.

The implementation in `src/validation/splits.py` compares the supplied SHA-256 mapping by split and calls a hash present in multiple partitions a cross-split duplicate. It keeps this separate from track-ID and artist-ID overlap checks. Equal SHA-256 values are evidence of matching byte sequences under the supplied mapping; they are not the same as duplicate track IDs, nor proof that source identities are equivalent.

Reproducibility is incomplete: `data/splits/` contains the audit JSON and an empty placeholder, not the split TSVs or checksum source file needed to reconstruct the result. The audit JSON does not bind the recorded counts to input hashes or a generator revision. Partition counts total 55,525, 84 less than the 55,609 clean-tags rows; genre-subset partitions total 55,094. Neither difference can be reconciled from the present inputs.

**Scientific interpretation:** The reported cross-split hash groups represent a plausible duplicate-audio leakage risk if the supplied hashes are correct and those splits were used for evaluation. This is a risk finding, not evidence that model training or evaluation actually used these splits. No model-training execution evidence was established. Do not claim that leakage occurred in a trained model.

**Required action:** Preserve the audit as `HOLD_PROVENANCE`; recover exact split and checksum inputs and their hashes; rerun the documented audit; resolve each hash group/partition mismatch; then have a scientific reviewer decide whether splits need revision. No split was changed.

## License chart classification

The local CSV contains these categories:

| Category | Records |
|---|---:|
| CC BY-NC-SA | 21,399 |
| CC BY-NC-ND | 15,584 |
| CC BY-SA | 9,933 |
| CC BY-ND | 3,303 |
| CC BY | 3,122 |
| CC BY-NC | 2,274 |
| Other | 86 |
| **Total** | **55,701** |

The chart legend groups green categories as “valid non-commercial research” and red categories as review/excluded. `src/ingestion/licenses.py` classifies CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA together as `APPROVED_NONCOMMERCIAL_RESEARCH`; it excludes ND variants and `Other` in the local pilot filter. This is a project policy label, not a license grant. The green group includes CC BY and CC BY-SA, which do not themselves impose NonCommercial, and combines SA and non-SA categories. The red group includes both CC BY-NC-ND and CC BY-ND, which have different NC conditions.

**Integrity finding:** The chart label and single approval bucket collapse distinct license conditions and can mislead readers into thinking every green category is restricted to non-commercial use or equivalently conditioned. Attribution applies across the CC BY families; SA applies only to SA variants; NC only to NC variants; ND has separate adaptation restrictions. The chart and table remain `HOLD_PROVENANCE`; they were not edited. A separately authorized correction should show each relevant condition distinctly and say that the project’s “eligible” filter is not a redistribution approval.

## Status

The recorded audit and category counts are verified as contents of local files. Reproduction, audio-hash source identity, actual use of these splits, and rights to distribute derived charts remain unresolved. No scientific-integrity finding is legal clearance; Phase 2B remains blocked.

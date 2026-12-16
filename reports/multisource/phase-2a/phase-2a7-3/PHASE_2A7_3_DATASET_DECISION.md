# Phase 2A.7.3 - Dataset Decision

## Comparison

| Criterion | GTZAN | FMA Small | MagnaTagATune | MTG-Jamendo |
|---|---|---|---|---|
| Local real audio | 999 valid WAV | Missing | Missing | Missing |
| Metadata completeness | 1,000 tracks, 10 genres | 8,000 small subset metadata | 25,863 clips metadata | 55,609 metadata |
| Label suitability | 10 native genres | 8 native genres | 188 native tags | 87/95 genre labels |
| Scientific validity | Dataset repeats and no artist IDs | Artist IDs and official splits | Artist split fix implemented; 45-folder leak | Official metadata/split evidence but audio absent |
| License evidence | No formal open license | Metadata CC BY 4.0; track licenses vary | Conflicting local claims | Track licenses and metadata claim unresolved |
| Provenance | Archive and cache hashes | Metadata ZIP and tracks hash | Two metadata hashes | Manifest and metadata hashes |
| Hardware cost | Small | ~7.15 GB audio | ~2.77 GB audio | Large |
| Integration cost | Low: adapter/cache/benchmark exist | Medium: audio acquisition and cache | Medium: audio acquisition and cache | High due to existing gates |
| Reproducible demo | Yes locally | No until audio | No until audio | No real audio |
| Internal-use status | Technical academic benchmark candidate | Conditional | Conditional/conflicted | Blocked |
| Redistribution | Not cleared | Not cleared | Not cleared | Not cleared |

## Decision

**PRIMARY_DATASET: GTZAN**

Reason:

- It is the only candidate with real local audio.
- Its adapter, cache, archive and generic benchmark path are implemented.
- It is small enough for a local demonstration.
- It has no MTG audio dependency.
- Static evidence is more complete than FMA and Magna.

This is a technical selection, not a legal clearance. GTZAN remains restricted by its lack of a formal open redistribution license and known scientific caveats.

**FALLBACK_DATASET: FMA Small**

Reason:

- Metadata and adapter exist.
- Per-track license fields and artist IDs are available.
- Audio can support a future real dataset path after acquisition and review.
- It is currently audio-blocked and cannot be used as a verified demo.

Magnatagatune remains excluded as primary/fallback for this phase because rights conflict, artist-count conflict and missing audio are all unresolved.

MTG-Jamendo remains historical and unsupported for a real-audio demo until evidence and audio close.

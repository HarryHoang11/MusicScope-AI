# Phase 2A.7.3 - Adapter Readiness

## GTZAN

| Criterion | Evidence | Result |
|---|---|---|
| Adapter implemented | `src/data/adapters/gtzan_adapter.py` | VERIFIED statically |
| Import success | Import probe exited `3221225781` | NOT VERIFIED |
| Metadata fields | 10 genres, track ID, primary label, split, audio path | Implemented |
| Real audio | 1,000 WAV candidates; 999 valid; 1 corrupt | VERIFIED locally |
| Audio path validation | SHA-256, decode and duplicate audit | Implemented |
| Label mapping | Native `gtzan_10_genres` | Implemented |
| Provenance | Archive SHA-256/MD5 and manifest | PARTIALLY VERIFIED |
| Split/evaluation | Generic benchmark supports single-label; artist IDs absent | Technical candidate |
| Existing tests | Adapter and backup E2E tests exist | NOT EXECUTED |
| Known failures | `jazz/jazz.00054.wav` corrupt; duplicate hashes; repeated recordings | UNRESOLVED scientific caveat |
| License evidence | Registry says no formal open copyright/license | UNRESOLVED |
| Internal-use status | Technical local demo is defensible if owner policy allows academic use | Technical candidate |
| Redistribution status | No formal clearance | BLOCKED |

## FMA Small

| Criterion | Evidence | Result |
|---|---|---|
| Adapter implemented | `src/data/adapters/fma_adapter.py` | VERIFIED statically |
| Import success | Import probe crashed | NOT VERIFIED |
| Metadata fields | MultiIndex tracks.csv, artist/track/license/split/genre | Implemented |
| Real audio | `fma_small.zip` absent; adapter resolves no local MP3 | NOT AVAILABLE |
| Audio path validation | `_resolve_audio_path()` and generic validation | Implemented but no current audio |
| Label mapping | Native `fma_small_8_top_genres` | Implemented |
| Provenance | Metadata archive and tracks hash | PARTIALLY VERIFIED |
| Split/evaluation | Official split values available; generic benchmark can be used after audio | Conditional |
| Existing tests | FMA unit and backup tests exist | NOT EXECUTED |
| Known failures | Audio ZIP large; per-track license scope unresolved | BLOCKED |
| License evidence | Metadata CC BY 4.0 claim; track CC licenses in CSV | PARTIALLY VERIFIED |
| Internal-use status | Conditional | PENDING owner/rightsholder |
| Redistribution status | Metadata not enough; audio not cleared | BLOCKED |

## MagnaTagATune

| Criterion | Evidence | Result |
|---|---|---|
| Adapter implemented | `src/data/adapters/magnatagatune_adapter.py` | VERIFIED statically |
| Import success | Import probe crashed | NOT VERIFIED |
| Metadata fields | annotations + clip info, artist, title, segment, URL and tags | Implemented |
| Real audio | MP3 parts absent | NOT AVAILABLE |
| Audio path validation | Generic validator after local audio resolution | Implemented but unused locally |
| Label mapping | Native 188-tag/multilabel taxonomy | Implemented |
| Provenance | Two CSV hashes match registered MIRG values | PARTIALLY VERIFIED |
| Split/evaluation | Artist-grouped split is implemented | Conditional |
| Existing tests | Magna unit test exists | NOT EXECUTED |
| Known failures | Folder split leaks 45 artists; 4,221 zero-tag clips | UNRESOLVED |
| License evidence | Local research-only versus CC BY-NC-SA conflict | UNRESOLVED |
| Internal-use status | Academic/research-only claim only | PENDING owner/rightsholder |
| Redistribution status | Audio/derived outputs not cleared | BLOCKED |

## MTG-Jamendo comparison

MTG has a complete executable adapter and metadata catalog, but no verified local real audio. It remains an active runtime branch and cannot be used as the verified real-data primary.

## Readiness verdict

No adapter is fully release-ready. GTZAN is the only verified local real-audio technical candidate. FMA and Magna are metadata-ready or implemented but audio-blocked.

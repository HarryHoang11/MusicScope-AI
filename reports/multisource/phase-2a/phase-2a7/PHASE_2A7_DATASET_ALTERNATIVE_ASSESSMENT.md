# Phase 2A.7 - Alternative Dataset Assessment

## Candidate summary

| Dataset | Real audio locally available | Metadata/labels | Rights evidence | Provenance | Training suitability | Assessment |
|---|---|---|---|---|---|---|
| GTZAN | Yes: 1,000 extracted WAV candidates; 999 valid, 1 corrupted | 10 native genres; 999 usable | No formal open-source license; academic benchmark only | Archived source + SHA-256/MD5, manifest, local file cache | Small, already adapted and cached | **Primary internal technical candidate** |
| FMA Small | No: metadata and 260 MB metadata extraction present; audio ZIP absent | 8 genres, artist metadata, track licenses | Track-level Creative Commons metadata; audio scope unresolved | Local metadata archive/manifest | Cannot run real audio without fma_small.zip | Fallback pending audio + rights |
| MagnaTagATune | No: metadata present; mp3 archive absent | 188 tags; artist and clip metadata | Local license claims conflict; 230/270 artist conflict | Metadata hashes exist; audio lineage absent | Metadata and adapters exist; no real audio | Not primary |
| Synthetic | No real audio | Generated 240 feature fixture | Not a third-party dataset; UI/testing only | Explicit synthetic origin labels | UI/test only | Never claim empirical research |
| MTG-Jamendo | No verified local audio | 55,609 metadata rows | Local track-license evidence incomplete for redistribution | Manifest and metadata hashes exist | Metadata and split logic exist; audio blocked | Historical/reference; active fallback only |

## GTZAN assessment

Evidence:

- `data/manifests/gtzan_manifest.json`
- `data/backup/gtzan/raw/genres.tar.gz`, SHA-256 `b28cc067ff6199bd826f5d1a6931458586d64acae7f44b2e882b7a97af057531`
- 1,000 real WAV candidates under `data/backup/gtzan/genres/`
- 999 valid and 1 corrupt track; cache `data/processed/cache/gtzan/features.parquet`
- GTZAN adapter and end-to-end test exist.

Rights:

- The registry labels it `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`.
- This supports only an internal academic technical pipeline if that policy is accepted; it does not establish redistribution rights.
- It is not suitable for a public release claiming a legal audio redistribution grant.

Scientific suitability:

- Small 10-class benchmark.
- Track-level artist IDs are absent.
- The archive has repeated byte-identical files and known cross-recording concerns.
- Leakage isolation can only be track/split-based, not artist-disjoint.

## FMA Small

FMA metadata is present and the adapter is implemented, but real audio is absent locally. Track-level CC licenses require field-specific review. It is a fallback only after:

1. Authorized acquisition of `fma_small.zip`.
2. SHA-1 and file-level verification.
3. Audio-per-track license review.
4. Artist-disjoint split and corrupt-file review.

## MagnaTagATune

Metadata exists, but MP3 audio is absent. Local rights statements conflict and the artist count conflicts at 230 versus 270. It is not a verified primary dataset.

## Recommendation

- **Primary technical fallback:** GTZAN, for an immediate, real-audio, MTG-free local pipeline demonstration.
- **Fallback after evidence closure:** FMA Small.
- **Do not promote:** MagnaTagATune until rights/count evidence closes.
- **Never use for empirical claims:** synthetic fixtures.
- **Keep MTG for historical/metadata reporting until rights and audio access are resolved.**

Immediate migration is technically feasible for the existing GTZAN adapter, cache and benchmark path. It is not release-ready because GTZAN rights and artist-disjoint scientific validity are unresolved.

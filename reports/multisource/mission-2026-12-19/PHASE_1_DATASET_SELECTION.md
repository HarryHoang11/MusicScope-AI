# Phase 1 — Dataset Selection Decision

**Selected Primary Training Dataset (Internal POC Only):** **`gtzan`** (`INTERNAL_POC_ONLY` / `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`)  
**Secondary Fallback Status:** **`fma_small`** (`CONDITIONAL_RESEARCH_CANDIDATE` — `METADATA_ONLY`, `0` local audio files)

---

## 1. Selection Criteria Evaluation

| Criterion | `gtzan` | `fma_small` | `magnatagatune` | `mtg_jamendo` |
|---|---|---|---|---|
| Real local audio present | **Yes (`999/1,000` WAVs)** | No (`0` MP3s) | No (`0` MP3s) | No (`0` MP3s) |
| Decodable without corruption | **Yes (`999` PASS, `1` quarantined)** | N/A | N/A | N/A |
| Task compatibility | **`single_label` (`10` genres)** | `single_label` (`8` genres) | `multi_label` (`188` tags) | `multi_label` (`87` genres) |
| Post-dedup usable sample size | **`984` tracks (`>= 92/class`)** | `5,188` verified CC metadata rows (audio missing) | Excluded (`HOLD`) | Excluded (`audio_status=BLOCKED`) |
| Permitted for internal POC research | **Yes (non-redistributable POC only)** | Blocked without local MP3 archive | No (`HOLD`) | No (historical ref only) |

---

## 2. Explicit Scope & Non-Claim Commitments

1. `gtzan` is selected strictly because it is the **only** local dataset with real, decodable audio on disk, allowing a verified, reproducible end-to-end migration -> deduplication -> split -> feature cache -> single-label ML training -> evaluation pipeline before the `2026-12-19` presentation.
2. `fma_small` migration is limited to honest `METADATA_ONLY` catalog-audit verification unless `fma_small.zip` (`~7.15 GiB`) is acquired; no FMA audio training or accuracy is claimed.
3. Because GTZAN lacks `artist_id` and carries `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`:
   - Trained GTZAN models MUST remain strictly under `models/experiments/` (`INTERNAL_POC_ONLY`), never promoted to `models/trained/` or claimed as open commercial/redistributable assets.
   - Split integrity reports MUST permanently state `artist_disjoint_verified = False` and retain exact disclosure of same-artist caveat (Sturm, 2013).

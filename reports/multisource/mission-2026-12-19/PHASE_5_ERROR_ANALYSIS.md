# MusicScope AI — Phase 5 Error Analysis (`HybridSoftVoting_257d`)

**Date:** `2026-12-13`  
**Source JSON:** [`models/experiments/gtzan_v2/error_analysis.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/error_analysis.json)  
**Test Scope:** `148` held-out tracks (`114` correct, **`34` misclassified**, error rate **`22.97%`**)  

---

## 1. Dominant Confusion Pairs

| True Genre | Predicted Genre | Count | Domain Interpretation |
|---|---|---:|---|
| `country` | `blues` | `3` | Acoustic guitar/vocal phrasing & moderate tempo overlap in `65` scalar + Mel summaries |
| `disco` | `hiphop` | `3` | Prominent 4/4 kick-drum groove & compressed rhythmic energy |
| `rock` | `blues` | `3` | Clean/crunch electric guitar riffing & bass/drum spectral timbre |
| `blues` | `country` | `2` | Bidirectional guitar-chord / blues-country timbre overlap |
| `hiphop` | `pop` | `2` | Mid-tempo percussion & vocal-forward spectral envelope |
| `hiphop` | `reggae` | `2` | Sub-bass prominence & syncopated groove patterns |
| `pop` | `country` | `2` | Vocal-chorus acoustic/ballad instrumentation overlap |
| `rock` | `disco` | `2` | High-energy 1970s/1980s drum/guitar rhythmic density |

*(Plus `15` single-occurrence confusion pairs across the remaining `15` errors.)*

---

## 2. High-Confidence Misclassifications & Layer-2 Near-Duplicate Check

- **High-Confidence Errors (`p >= 0.70`):**
  1. `gtzan::disco.00063`: true `disco`, pred `hiphop` (`p = 0.8813`)
  2. `gtzan::disco.00085`: true `disco`, pred `hiphop` (`p = 0.7900`)
  3. `gtzan::blues.00082`: true `blues`, pred `country` (`p = 0.7186`)
  4. `gtzan::pop.00086`: true `pop`, pred `disco` (`p = 0.7164`)
- **Cross-Split Layer-2 Near-Duplicate Flag Audit:**
  - **`0 / 34`** misclassified held-out test tracks carry `cross_split_layer2_near_dup_flag = true`.
  - Cross-split Layer-2 acoustic near-duplicates (e.g. `pop.00015`/`pop.00022`, `jazz.00039`/`00065` flagged in Phase 3) tend to push *matching* test tracks toward correct predictions rather than causing errors; therefore, naive held-out accuracy (`77.03%`) must still carry the Phase 3 `artist_disjoint_verified = False` and cross-split near-duplicate disclosure alongside it.
- **Genres with Highest vs Lowest Held-Out F1:**
  - Highest F1: `classical` (`0.9677`), `jazz` (`0.9655`), `metal` (`0.8966`), `reggae` (`0.8485`).
  - Lowest F1: `rock` (`0.6154`, recall `53.3%`), `disco` (`0.6154`, recall `53.3%`), `pop` (`0.6429`), `country` (`0.6875`).

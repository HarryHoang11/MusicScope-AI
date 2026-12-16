# PHASE 12H — GITHUB LARGE FILE POLICY & REPOSITORY STORAGE AUDIT

- **Project:** MusicScope AI
- **Audit Scope:** Strictly read-only Git object & tree inspection (`git ls-files`, `git ls-tree -r --long HEAD`, `git rev-list --all --objects`); **zero Git history rewrites, zero commits, zero pushes executed**.

---

## 1. Tracked Large Files in Git History (`git rev-list --all --objects`)

| Tracked File Path | Exact Size (Bytes / MiB) | Tracked in `HEAD` (`9a4d015`) & Ancestors | GitHub `>100 MiB` Block Status |
|---|---:|---|:---:|
| `data/backup/fma/metadata/fma_metadata/features.csv` | `951,117,185` B (`907.06 MiB`) | Introduced in `73f7ac2`, present in `5f2dbd6`, `9a4d015` (`phase-8-accuracy-reliability` only; absent from `main` & `4e1c667`) | **BLOCKS PUSH (`9.07x` limit)** |
| `data/backup/fma/metadata/fma_metadata/tracks.csv` | `260,414,445` B (`248.35 MiB`) | Same as above (`73f7ac2`+) | **BLOCKS PUSH (`2.48x` limit)** |
| `data/backup/fma/metadata/fma_metadata/raw_tracks.csv` | `122,246,181` B (`116.58 MiB`) | Same as above (`73f7ac2`+) | **BLOCKS PUSH (`1.17x` limit)** |
| `data/backup/fma/metadata/fma_metadata/raw_albums.csv` | `24,144,296` B (`23.03 MiB`) | Tracked since `73f7ac2` | `<100 MiB` (bloats clone) |
| `data/processed/migration/fma_small/precomputed_features.parquet` | `21,708,559` B (`20.70 MiB`) | Added in `9a4d015` | `<100 MiB` (should stay local/ignored) |
| `data/backup/magnatagatune/metadata/annotations_final.csv` | `21,491,509` B (`20.50 MiB`) | Tracked since `73f7ac2` | `<100 MiB` (raw dataset CSV) |
| `data/backup/fma/metadata/fma_metadata/raw_artists.csv` | `14,044,281` B (`13.39 MiB`) | Tracked since `73f7ac2` | `<100 MiB` (raw dataset CSV) |
| `data/processed/cache/gtzan/mel_spectrograms.npz` & `cache_v2/.../mel_spectrograms.npz` | `13,046,877` B & `12,863,316` B | Tracked (`73f7ac2` / `5f2dbd6`) | `<100 MiB` (cache binaries) |

*(Note: Unpacked files such as `data/backup/gtzan/raw/genres.tar.gz` `1.23 GB`, `fma_metadata.zip` `358 MB`, and `models/experiments/gtzan_v2/model_bundle.joblib` `36.7 MB` are already ignored properly by `.gitignore` and are **not** in Git blobs.)*

---

## 2. Parquet Compactness & `.gitignore` Evaluation

- **Raw CSV vs Migrated Parquet Compression:**
  - `fma_full_metadata.parquet` (`106,574` tracks): **`5,165,532` B (`4.93 MiB`)** vs `tracks.csv` + `raw_tracks.csv` (`364.9 MiB`) — **~74x smaller**.
  - `canonical_dataset_v2.parquet` (`90,472` records, all `4` sources): **`2,561,350` B (`2.44 MiB`)**.
  - `unified_split_assignments.parquet` (`90,472` records): **`671,471` B (`0.64 MiB`)**.
  - `fma_small/canonical_tracks.parquet` (`8,000` records): **`245,166` B (`0.23 MiB`)**.
  - **All Phase 12 canonical Parquet files stay well below both `50 MiB` warnings and `100 MiB` hard limits**, and **none should be committed as raw multi-hundred-MB CSVs**.
- **Why `.gitignore` Did Not Prevent `73f7ac2` Push Failure:**
  - `.gitignore` line 16 already contains `data/backup/`, **but** `.gitignore` does not untrack already-tracked files once added (`73f7ac2`). Meanwhile lines 18–20 (`data/processed/*.parquet`) only ignore root-level files in `data/processed/`, not nested `data/processed/**/` subdirectories (`cache_v2/`, `migration/`, `unified/`).

---

## 3. Recommended Storage & Remediation Policy (For Owner Approval Only)

1. **Keep Raw Data Local Only:** Never store `raw_tracks.csv`, `tracks.csv`, `features.csv`, `annotations_final.csv`, `.mp3`, `.wav`, or `.npz` binary caches in Git source history; retain scripts, Schema v2 validators, small JSON manifests, and SHA-256 verification checksums in Git.
2. **Tighten `.gitignore` Before Future Commits:** Expand `data/processed/` ignore patterns to `data/processed/**/*.parquet`, `data/processed/**/*.npz`, `data/processed/cache_v2/`, `data/processed/unified/*.parquet`, while keeping lightweight JSON manifests/reconciliation reports reviewable if desired.
3. **Owner-Approved History Cleanup Options (Outside Scope Here — Not Executed):**
   - Because `features.csv`, `tracks.csv`, and `raw_tracks.csv` reside inside commits `73f7ac2`, `5f2dbd6`, and `9a4d015` (not yet pushed to `origin/phase-8-accuracy-reliability`!), removing them requires creating a verified local backup first and then rewriting ONLY local unpushed commits (e.g., `git filter-repo --invert-paths --path data/backup/fma/` or clean branch reconstruction from `4e1c667` excluding `data/backup/`) after explicit owner sign-off, rather than Git LFS (which pushes 1.3+ GB onto public/free LFS quota without research necessity).
4. **License Boundary:** Never publish synthetic artifacts or `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` assets (`GTZAN` `.wav` files) to any public remote.

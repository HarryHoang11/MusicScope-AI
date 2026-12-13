# PHASE 2A — PRE-CHANGE BASELINE SNAPSHOT

- **Timestamp (Local):** `2026-12-12T11:08+07:00`
- **Repository Root:** `D:/CSA/MusicScope AI`
- **Branch:** `phase-8-accuracy-reliability`
- **HEAD:** `73f7ac27ff444595f909bdb3351f3645da25230a`
- **Remote Ref (`origin/phase-8-accuracy-reliability`):** `4e1c66786204f49f27eef896fbd51d893068af9c`
- **Active Worktrees Observed (Untouched):**
  - `D:/CSA/MusicScope AI` (`73f7ac2` `[phase-8-accuracy-reliability]`)
  - `D:/CSA/MusicScope AI-baseline-4e1c667` (`4e1c667` `(detached HEAD)`)
  - `D:/CSA/MusicScope AI-integration-pandas` (`eca86bd` `[integration/pandas-3-compat]`)
  - `D:/CSA/MusicScope AI-pandas-fix` (`e57970c` `[fix/pandas-3-compat]`)

---

## 1. Pre-Existing Git Status & Untouched Target Check

- **Pre-existing modified tracked files (`6`):**
  - `outputs/exports/ephemeral_audio_features_provenance.json`
  - `outputs/exports/synthetic_classification_comparison_provenance.json`
  - `outputs/exports/synthetic_correlations_fdr_provenance.json`
  - `outputs/exports/synthetic_descriptive_stats_provenance.json`
  - `outputs/exports/synthetic_kmeans_assignments_provenance.json`
  - `outputs/exports/synthetic_per_label_evaluation_provenance.json`
- **Pre-existing untracked directory:** `reports/multisource/` (`7` files from Phase 0–1)
- **Target files (`benchmark.py`, `dataset_builder.py`, `.gitignore`, `package_release.py`):** Zero uncommitted changes at baseline.
- **Line-ending baseline (`packages.txt`):** `core.autocrlf=true`, on-disk `packages.txt` = `19` bytes (`libsndfile1\nffmpeg\n`, Unix LF, `has_CR=False`).

---

## 2. Environment Baseline

- **Project `.venv` (`D:\CSA\MusicScope AI\.venv\Scripts\python.exe`):**
  - Python `3.14.8` | pytest `9.2.0` | NumPy `2.5.5` | pandas `3.1.1` | scikit-learn `1.9.1`
- **System Python (`py -3.14`):**
  - Python `3.14.8` | pytest `9.1.1` | NumPy `2.5.3` | pandas `3.0.6` | scikit-learn `1.9.1`

---

## 3. Directory Sizes & File Counts Baseline

| Directory | Files | Size (MB) |
|---|---:|---:|
| `data` | 2,085 | 4,226.62 |
| `data\raw` | 34 | 76.82 |
| `data\processed` | 5 | 13.02 |
| `data\manifests` | 11 | 22.10 |
| `data\backup` | 2,030 | 4,111.76 |
| `data\splits` | 2 | 0.02 |
| `models` | 5 | 0.06 |
| `outputs` | 31 | 0.63 |
| `reports\multisource` (Phase 0–1) | 7 | 0.11 |

---

## 4. SHA-256 Baseline of Critical Provenance, Manifests, Cache, Model & Reports

| Relative Path | Size (Bytes) | SHA-256 |
|---|---:|---|
| `data\manifests\audio_channel_probe.json` | 2,038 | `95AF6918AEBFFF64043C1DCFA1A1945EC5C34FF337B105707C701D8F389C2F48` |
| `data\manifests\fma_small_manifest.json` | 1,206 | `5A303562D2E4A10AB2B8FC61C504BB529F6E6473D3E4B03FDC98922F8E4443C0` |
| `data\manifests\gtzan_manifest.json` | 6,186 | `052831CA3ED29180DE9FC807DDF3564BE8118DCEA0FF70CCC429DB3E80407768` |
| `data\manifests\magnatagatune_manifest.json` | 1,519 | `4B4B1FBAA19054EF38A5B0FBDF103A7B67006116B246EBBF9303D3C195F5D48F` |
| `data\manifests\mtg_jamendo_manifest.json` | 1,406 | `6B25C161EF9ED1A74229AC14116D6E923B4A274492EC62B3AF5B536DAD795271` |
| `data\processed\cache\gtzan\extraction_status.json` | 805 | `1A68B1279224FFAC591D84E4AEB44EC5B74787160C65A8213CDBD8E66A6019B9` |
| `data\processed\cache\gtzan\failed_tracks.csv` | 305 | `06539B1238DDD61E3F1718E2CCF309A7ED0B9F8FCC2CA700B4C471FA17690E8E` |
| `data\processed\cache\gtzan\features.parquet` | 601,995 | `5B0E6536565CD3758DDD0C97E3AB6FCD9CDD983543B1B03966690E29894201FF` |
| `data\processed\cache\gtzan\mel_spectrograms.npz` | 13,046,877 | `1D1A03F176155514B188929718D5DFDB475BD6E302475F486C7FEB58DE91836C` |
| `data\splits\split_audit.json` | 16,757 | `B39A635146DCC88A41471AF22A14222581FE531E7C859D099B973D62040403AD` |
| `models\experiments\gtzan\evaluation_report.json` | 32,441 | `3DAB25B7D5128880EDE560003F26B63B7657EFC587A63E1374721E7D706703F6` |
| `models\experiments\gtzan\model_bundle.joblib` | 24,071 | `7381C6C87DC85C7EEDBB7A6BB6C9BB69FAB439EAEE75BCECA71D72DADFDDA726` |
| `models\experiments\gtzan\model_config.json` | 2,870 | `405A2175E41CFA39E1A35846E9DDEB998A7070FA8D576F47A0B043BF9FFD6FF8` |
| `outputs\exports\ephemeral_audio_features_provenance.json` | 2,186 | `5BCFC1DDD628142064EBF92A5A1BFA0C14E330006FA7FE4BA86E0967C69AE484` |
| `outputs\exports\research_provenance.json` | 582 | `87482029768B1D57435DB8DDC73CE661CE253C0F369D6E68DA1CC6C9EF260B35` |
| `outputs\exports\synthetic_classification_comparison_provenance.json` | 1,208 | `18CE010D4A432EDAD6CBC3BA33778C8F7E355332135FC6B0DFC0D5DBB57B2556` |
| `outputs\exports\synthetic_correlations_fdr_provenance.json` | 1,239 | `35F09F24F09A7DE768ABBEA1C2D53A898597731B91D1BBD49B9E9AE8C86976F8` |
| `outputs\exports\synthetic_descriptive_stats_provenance.json` | 1,249 | `C62EB30A0D92EAE87A338502CD77F75D3383AA411110139A4048E9D188762DDB` |
| `outputs\exports\synthetic_kmeans_assignments_provenance.json` | 1,091 | `7B8A26992B1661C701B1CC565F4FD110A3851324D537DEAAA9E2A5B96071C515` |
| `outputs\exports\synthetic_per_label_evaluation_provenance.json` | 1,160 | `9B475622A8E267F02B573A205DBD4ED540189B53809155B9693462019BEA67DE` |
| `reports\multisource\ARCHITECTURE_PROPOSAL.md` | 20,888 | `18CDA2A3420F5F76021575496F5BA99063BE5F88E2CB7B25F2B60BBDC8459695` |
| `reports\multisource\IMPLEMENTATION_ROADMAP.md` | 8,765 | `FFBBCD2DBF2C82F3B0DC749017964B93E2E930DDB6B130F4EB3E59923D241367` |
| `reports\multisource\LICENSE_MATRIX.md` | 10,396 | `D0D5B5867E6F736ABBE024918C1D41F225CD7D2411DC8AF65D4D5AF071079B5F` |
| `reports\multisource\PHASE_0_AUDIT.md` | 29,458 | `496DF0C520639A2FAEB4A1457FD2A969C1EF6CD61A7D5298B9063780BA707C9E` |
| `reports\multisource\RISK_REGISTER.md` | 11,895 | `8BBE85F7C947952715653AFE5E7225DEB4E2245413C356815B773AEC3F061CAB` |
| `reports\multisource\SOURCE_AVAILABILITY_MATRIX.md` | 25,556 | `3D2F4FB52983602D52DE51337443FF81A89B24E80C91634F210E15F0384A171C` |
| `reports\multisource\STORAGE_ESTIMATES.md` | 11,581 | `632BFC44EB7895FB9AA6762494289F60BFB2A66AEA1265632AE556AA6E419D1F` |

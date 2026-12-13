# PHASE 11F — FAILURE CONTINGENCY & BACKUP PLAN REPORT

- **Project:** MusicScope AI
- **Audit Mode:** Empirically Tested Failure Modes (`scratch/phase11_cd_audit.py` + `scratch/phase11_efg_audit.py` + browser QA)
- **Offline Capability:** Verified **100% functional offline** once Python environment and local artifacts (`data/`, `models/`) are present.

---

## Failure-Recovery Matrix (`8` Scenarios Verified)

| # | Risk / Failure Scenario | Verification Evidence | Immediate Presenter Action (During Demo) | Max Recovery Time |
|---|---|---|---|---|
| **1** | **Port `8501` busy or Streamlit server crashes** | Startup benchmark (`task-4757`): Uvicorn bound in `~1.85s` (`--server.headless true`) | Launch on fallback port `.venv\Scripts\streamlit.exe run app.py --server.port 8502 --server.headless true` and open `http://localhost:8502` | `< 5s` |
| **2** | **Direct sub-route URL returns transient 404 or slow cold settle** | Observed in browser QA (`step_6` -> `step_11` settled cleanly via sidebar) | Always open root `http://localhost:8501/` first and click the left-sidebar `st.page_link` items | `< 3s` |
| **3** | **Page 10 uploaded audio fails (`0` bytes, `<1.0s`, corrupt, or `._*` sidecar)** | Tested `empty_bytes`, `corrupt_bytes`, `._blues.00000.wav`, `short_0_5s`, `bad.txt` in `phase11_cd_audit.py` — all failed closed safely with clear `ValueError` | Show fail-closed validation message transparently, then click built-in fallback **"Tạo Tệp WAV Sóng hài Kiểm thử (4 giây)"** (`2.16s`, `0` exceptions) OR upload verified clean `blues.00000.wav` | `< 3s` |
| **4** | **Missing or unreadable `model_bundle.joblib` during live analysis** | Tested `bundle_dir=absent` in both `phase11_cd_audit.py` & `phase11_efg_audit.py` -> structured `{'available': False, 'policy_disposition': 'INTERNAL_POC_ONLY', 'reason': '...'}` | DSP analysis (Waveform, Mel, MFCC, 65 features) continues operating cleanly without crash; pivot directly to `Page 09` pre-evaluated test metrics & confusion matrix | `Instant` |
| **5** | **Venue Wi-Fi / internet disconnects completely** | Live Chromium & all `15` `AppTest` routes + `predict_gtzan_v2_poc_from_waveform` executed with zero remote API calls (`offline_ready = True`) | Continue presentation offline seamlessly (no external HuggingFace/GitHub/Spotify calls required at runtime) | `0s` *(offline-native)* |
| **6** | **Slow cold render on `01_Overview` (`~27s`) during tight demo window** | Measured `pages/01_Overview.py` at `27.45s` (`BACKUP_BUNDLE_S=7.02s`, `ttl=15` cache window) | Pre-load `01_Overview` 10 seconds before presenting OR start on `Home` + `02_Dataset_Explorer` (`~3.2s`) where charts/KPIs already render immediately | `Pre-warmed` |
| **7** | **Browser freezes / unresponsive tab during interactive demo** | `task-4846` CLI metrics & `evaluation_report.json` JSON + Markdown reports verified offline | Switch to backup pre-opened Chrome tab (`09_Model_Evaluation`), pre-generated report artifacts in `reports/multisource/mission-2026-12-19/phase-11/`, or CLI parity command | `< 5s` |
| **8** | **Jury challenges copyright, missing `artist_id`, or synthetic data separation** | Proven directly on disk: `compatible_with_v2=False` for prod, `artist_disjoint_verified=False`, `6` Layer-2 pairs logged, `0` MTG audio, `0` PII | Cite governance badges, red `THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN` notice, `Page 12` `INSUFFICIENT REAL LISTENER DATA`, and `Page 09` Sturm (2013) disclosure openly as deliberate engineering transparency | `Immediate` |

---

## Pre-Presentation 60-Second Startup Checklist

1. Activate `.venv` cleanly in `D:\CSA\MusicScope AI`.
2. Start server: `.venv\Scripts\streamlit.exe run app.py --server.port 8501 --server.headless true`.
3. Open `http://localhost:8501/`, click `01_Overview` & `02_Dataset_Explorer` once to warm caches before jury arrives.
4. Stage clean local test WAV (e.g., `data/backup/gtzan/genres/blues/blues.00000.wav` — never `._*` AppleDouble sidecars) on an accessible desktop/demo shortcut.
5. Verify no unintended file writes occurred afterward (`git status --short`).

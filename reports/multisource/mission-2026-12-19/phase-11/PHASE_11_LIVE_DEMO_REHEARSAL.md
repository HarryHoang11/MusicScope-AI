# PHASE 11E — LIVE DEMO REHEARSAL REPORT & PRESENTATION SCRIPTS

- **Project:** MusicScope AI
- **Rehearsal Date:** `2026-12-13`
- **Verification Basis:** Live Chromium browser QA (`http://localhost:8501`, all 15 routes + real WAV upload + Presentation Mode toggle) + isolated `AppTest` rehearsal (`HOME_PRESENTATION_TOGGLE`, `PAGE10_HARMONIC_FALLBACK`, offline `HybridSoftVoting_257d`).
- **Golden Presentation Rule:** Present only empirically verified results; explain what each metric measures; never state correlation as causation (`Page 05`) or cluster inspection as supervised classification (`Page 06`); never blur real MTG metadata, GTZAN `INTERNAL_POC_ONLY` audio PoC, and synthetic UI previews.

---

## 1. Rehearsed Interactive Flows Verified Live

| Demo Flow Step | Route / Surface | Verified Result | Elapsed / Latency Observed |
|---|---|---|---|
| Opening & Governance Strip | `Home` (`app.py`) | 15 sidebar links + 4 governance badges + Presentation Mode 9-step card expanded cleanly (`3241 -> 4745` chars, `0` exceptions) | Cold `3.99s` / Warm `2.02s` (`AppTest`) |
| Primary Catalog & Governance | `01_Overview` & `02_Dataset_Explorer` | `55,609` MTG tracks, `3,565` artists, `36,728` CC licenses, `0` MTG audio (`BLOCKED`), all 7 Plotly charts crisp | `02` Cold `3.46s` / Warm `3.21s` (`AppTest`) |
| Statistics & ML Leakage Guards | `04`–`08` | Clear `THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN` notice, `Page 05` explicit `Correlation != Causation` box + KaTeX (`2`), `Page 06`/`07` leakage firewall callouts | `1.00s`–`1.37s` each (`AppTest`) |
| Held-Out Model Evaluation | `09_Model_Evaluation` | `HybridSoftVoting_257d` (`hybrid_257d`): Test `Accuracy 0.7703` (`114/148`), `Balanced Acc 0.7705`, `Macro-F1 0.7660`, `Weighted-F1 0.7659`, `mAP 0.8265`, CV `0.7740±0.0444`, 2 Plotly charts | Cold `1.54s` / Warm `1.56s` (`AppTest`) |
| Live `.wav` Upload & PoC Inference | `10_Audio_Analyzer` (`blues.00000.wav`) | Decoded `30.01s @ 22,050 Hz`, rendered audio player + 3 Plotly DSP charts + **BLUES `89.6%`** (`INTERNAL_POC_ONLY`, `0` exceptions) | Browser end-to-end `16.58s` (CLI extract+infer `~1.0–3.1s`) |
| Built-in DSP Fallback Signal | `10_Audio_Analyzer` button | `"Tạo Tệp WAV Sóng hài Kiểm thử (4 giây)"` produced 4s harmonic WAV, synthetic banner, 65 features & PoC test flow (`0` exceptions) | `2.16s` (`AppTest`) |
| Listener Privacy & Similarity | `12_Listener_Trends` & `13_Music_Similarity` | `Page 12`: `0` surveys / `0` logs (`INSUFFICIENT REAL LISTENER DATA`, `0 PII · 0 Spotify`). `Page 13`: separates 5-feature MTG metadata (`55,609` tracks) from synthetic 65F | `12`: `1.97s`/`1.94s`; `13`: `4.03s`/`3.64s` |
| Methodology & Reproducible Reports | `11_Research_FAQ` & `14_Research_Reports` | `56` KaTeX equations (`0` raw LaTeX leak), 7 academic report types + seed control (`42`) ready on demand | `11`: `2.79s`/`2.34s`; `14`: `1.00s`/`1.16s` |

---

## 2. Rehearsed Track A — 5-Minute Concise Defense Walkthrough

1. **`0:00 – 0:45` | Problem, Scope & Governance (`Home`)**:
   - Open `http://localhost:8501/`, enable **Presentation Mode**, and explain MusicScope AI as a scientific MIR analytics and reproducible audio governance platform (academic research scope, zero Spotify data).
   - Point directly to the governance status strip distinguishing **verified MTG metadata** (`55,609` tracks), **blocked MTG audio** (`0` local files), **isolated GTZAN PoC** (`984` clean WAVs), and **synthetic UI-only previews**.
2. **`0:45 – 1:45` | Data Quality, Privacy & Anti-Leakage Architecture (`02_Dataset_Explorer`, `06`/`07`/`12`)**:
   - Show `02_Dataset_Explorer` (all 7 distribution/license charts over real MTG metadata).
   - Emphasize engineering discipline: excluding `1,012` macOS `._*` sidecars, quarantining corrupt/conflicting GTZAN files (`1` corrupt `jazz.00054`, `2` conflicting `metal.00058`/`rock.00016`, `13` exact SHA duplicates), strict 5-column metadata boundary on `13_Music_Similarity`, and `0 PII` / `INSUFFICIENT REAL LISTENER DATA` honesty on `12_Listener_Trends`.
3. **`1:45 – 3:00` | Model Architecture & Scientific Evaluation (`09_Model_Evaluation`)**:
   - Explain why **`HybridSoftVoting_257d`** (`65` Librosa DSP descriptors + `192` Log-Mel summary stats = `257d`) was chosen strictly via Validation (`Macro-F1 0.7772`), never tuned on Test.
   - Translate held-out test metrics (`n=148`) plainly:
     - **`Accuracy = 0.7703` (`114/148`)**: overall percentage of unseen tracks classified correctly (vs `10.1%` naive majority baseline).
     - **`Macro-F1 = 0.7660`**: equal-weighted F1 average across all `10` genres so strong performance on `classical` (`0.9677`) or `jazz` (`0.9655`) cannot hide weaker genres like `disco` or `rock` (`0.6154`).
     - **`mAP = 0.8265`**: confidence-ranking quality across all thresholds (`5-Fold CV = 0.7740±0.0444`).
   - Proactively state honest limitations: `GTZAN = INTERNAL_POC_ONLY` (`RESEARCH_ONLY_UNCLEAR_COPYRIGHT`), lacks `artist_id` (`artist_disjoint_verified=False`, Sturm 2013 caveat, `6` Layer-2 cross-split near-duplicate candidate pairs).
4. **`3:00 – 4:20` | Live Audio Demo (`10_Audio_Analyzer`)**:
   - Upload clean `blues.00000.wav` -> walk briefly through Waveform, Log-Mel Spectrogram, MFCCs, Tempo (`123.0 BPM`), Spectral Centroid (`1785 Hz`), and **BLUES (`89.6%`)** tagged explicitly `[EXPERIMENTAL / INTERNAL POC ONLY]`.
5. **`4:20 – 5:00` | Future Work & Defense Summary (`11_Research_FAQ` or `14_Research_Reports`)**:
   - Conclude with the next milestone: acquiring legally cleared, artist-identified real multi-label audio to unlock full MTG-Jamendo training under the validated Schema v2 & leak-proof split pipeline.

---

## 3. Rehearsed Track B — 10–12 Minute Complete Jury Walkthrough

| Time | Route | Talking Points & Scientific Nuance |
|---|---|---|
| `0:00–1:30` | `Home` (`/`) | System architecture, 3-tier strict separation (`Real Metadata`, `Real GTZAN Audio PoC`, `Synthetic UI Preview`), Presentation Mode roadmap. |
| `1:30–3:00` | `01_Overview` & `02_Dataset_Explorer` | Pre-open `01_Overview` before presenting (`~27s` cold metadata/backup status bundle refresh) or lead on `02_Dataset_Explorer` (`~3.2s`); show `55,609` MTG tracks -> `36,728` eligible CC -> `349` pilot candidates (`0` local MP3), plus cross-dataset availability table explaining why FMA/Magna/GTZAN/MTG scores are NEVER mixed across taxonomies. |
| `3:00–4:30` | `03`–`07` (`Features`, `Stats`, `Correlation`, `KMeans`, `PCA`) | Show `65` independent DSP features (`0` Spotify); explain `BH-FDR` multiple-testing control and **why correlation does not imply causation** (`Page 05`); explain K-Means unsupervised feature firewall (`genre_tags`/`split` dropped before `fit()`; post-hoc label inspection only for interpretation on `Page 06`); explain Train-only `StandardScaler + PCA` `.transform()` integrity (`Page 07`). |
| `4:30–6:30` | `08` & `09` (`Classification` & `Model Evaluation`) | Compare `65F` baselines (`LogisticRegression`, `LinearSVC`) vs `HybridSoftVoting_257d` (`+7.43pp` / `+8.78pp` Acc gain); inspect Confusion Matrix (`34` misclassifications, e.g., `country->blues`, `disco->hiphop`, `rock->blues`), 95% Bootstrap CIs (`[0.7027, 0.8378]`), and honest `INTERNAL_POC_ONLY` + missing `artist_id` caveats. |
| `6:30–8:30` | `10_Audio_Analyzer` | Live upload of real `.wav`, inspect physical acoustics (RMS energy, Spectral Centroid brightness, ZCR, 20 MFCCs, Log-Mel 64-band energy) + live `HybridSoftVoting_257d` inference (`1e-16` parity with offline feature cache). |
| `8:30–10:00` | `12_Listener_Trends` & `13_Music_Similarity` | Privacy by Design (`0 PII`, zero fake listener claims); contrast `Page 13`'s `5` real metadata descriptors (`duration`, tag counts) vs opt-in synthetic DSP preview. |
| `10:00–11:30` | `11_Research_FAQ`, `14_Research_Reports` & Q&A | Highlight `56` rendered KaTeX formulas in Research FAQ + on-demand multi-format (`.md`, `.html`, `.pdf`, `.csv`, `.json`) SHA-256 provenance reporting (`Page 14`). Close with production boundary & legal roadmap. |

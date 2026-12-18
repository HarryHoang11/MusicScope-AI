# MUSIC SCOPE AI — PRESENTATION OUTLINE

## Presentation for December 19, 2026
**Duration**: 10–12 minutes (12–15 slides)  
**Project**: MusicScope AI at `D:\CSA\MusicScope AI`  
**Status**: Three-tier data model standardized; Python execution environment broken (cannot run live demo)

## SLIDE 1: Introduction and Motivation

| Element | Content |
|---|---|
| **Slide title** | MusicScope AI: Scientific Audio Analysis with Three-Tier Data Integrity |
| **Key message** | A forensic audit framework for audio dataset verification with explicit, honest disclosure of what can and cannot be claimed. |
| **Slide content** | • Scientific audio analysis platform <br>• Forensic audit of GTZAN v2 dataset <br>• Three-tier data status model <br>• Presentation readiness assessment |
| **Visual** | Project logo or simple diagram: three tiers (Production BLOCKED → Internal POC AVAILABLE → Synthetic DEMO/TEST ONLY) |
| **Speaker notes** | "Good morning/afternoon. Today I'll present MusicScope AI, a platform for scientific audio analysis that recently underwent a thorough forensic audit. The key takeaway is that we now have a standardized three-tier data model that honestly discloses what's verified, what's available for internal experiments, and what's strictly for demonstration." |

**Time**: 1 min

## SLIDE 2: Problem Statement and Research Questions

| Element | Content |
|---|---|
| **Slide title** | Problem Statement & Research Questions |
| **Key message** | MusicScope AI addresses the need for transparent, verifiable audio dataset provenance and explicit disclosure of data status tiers. |
| **Slide content** | • Why audit audio datasets? <br>• How to distinguish production-grade from internal POC from demonstration data? <br>• What are the GTZAN v2 limitations? <br>• How should synthetic data be labeled? |
| **Visual** | Bullet points or simple list of research questions |
| **Speaker notes** | "The motivation for this work is straightforward: in audio machine learning, it's all too common to encounter ambiguous claims about dataset size, split integrity, and model readiness. This project tackles that by implementing a three-tier data model and conducting a forensic audit of the GTZAN v2 dataset, with all evidence publicly documented." |

**Time**: 1 min

## SLIDE 3: System Architecture

| Element | Content |
|---|---|
| **Slide title** | System Architecture |
| **Key message** | MusicScope AI consists of a forensic audit script (audit_gtzan.py), 15 Streamlit pages, and a three-tier data status model. |
| **Slide content** | • audit_gtzan.py: Non-destructive GTZAN audio audit (72 Pylance diagnostics fixed) <br>• 15 Streamlit pages: navigation, dataset exploration, PCA, K-Means, classification <br>• Three-tier data model: Production BLOCKED / Internal POC AVAILABLE / Synthetic DEMO/TEST ONLY <br>• Data pipeline: audio verification → feature cache → model → evaluation |
| **Visual** | High-level flowchart: Audio files → SHA-256 verification → Feature extraction (65 DSP + 192 Log-Mel) → 257-dimensional cache → Model (HybridSoftVoting_257d) → Evaluation |
| **Speaker notes** | "The architecture is relatively straightforward. At the base, we have the GTZAN dataset — 1000 WAV files across 10 genres. The audit script verifies each file's integrity via SHA-256, detects duplicates and conflicting labels, and produces a cache of 984 eligible unique tracks. Features are extracted as 65 Librosa DSP features plus 192 Log-Mel spectrogram coefficients, yielding 257-dimensional vectors. A hybrid soft-voting model is trained on 688 training tracks, and evaluated on 148 test tracks. The entire pipeline is orchestrated through 15 Streamlit pages for exploration and demonstration." |

**Time**: 2 min

## SLIDE 4: Dataset Sources and Data Pipeline

| Element | Content |
|---|---|
| **Slide title** | Dataset Sources and Data Pipeline |
| **Key message** | Three tiers of data availability with explicit status labels. |
| **Slide content** | **PRODUCTION** (BLOCKED): <br>• MTG-Jamendo audio: unavailable locally <br>• FMA Small: 0 local MP3 files <br>• MagnaTagATune: licensing restrictions unresolved <br><br>**INTERNAL POC** (AVAILABLE): <br>• GTZAN v2: 984 eligible records <br>• Train: 688, Validation: 148, Test: 148 <br>• Model: HybridSoftVoting_257d, single-label classification <br>• Track-level SHA-256 split disjointness verified <br><br>**SYNTHETIC** (DEMO/TEST ONLY): <br>• 240 synthetic records <br>• 440 Hz demonstration signals <br>• Strictly isolated from real model training and evaluation |
| **Visual** | Three-column layout with tier labels and key stats |
| **Speaker notes** | "Let's look at the data. Production-grade data is blocked — we don't have MTG-Jamendo, FMA Small has zero local MP3s, and MagnaTagATune has unresolved licensing. For internal POC, we have GTZAN v2: 984 eligible unique tracks after deduplication and conflict exclusion, split 688/148/148 with zero SHA-256 overlap across all three splits. The model is HybridSoftVoting_257d, a single-label classifier using 257-dimensional feature vectors (65 DSP + 192 Log-Mel). For synthetic data, we have 240 isolated records with 440 Hz demonstration signals, strictly separated from any real model training or evaluation." |

**Time**: 2 min

## SLIDE 5: Data Quality and Forensic Audit

| Element | Content |
|---|---|
| **Slide title** | Data Quality and Forensic Audit |
| **Key message** | GTZAN v2 cache verified: 984/984 tracks (100% coverage), all SHA-256 unique, 0 overlap across splits. |
| **Slide content** | • Original GTZAN: 1000 WAV candidates, 999/1000 cache coverage <br>• Val split mismatch: 147/148 ✗ (root cause: conflicting-label SHA-256 handling) <br>• Test split mismatch: 149/148 ✗ (same root cause) <br>• GTZAN v2 fixes: 984/984 eligible tracks, correct splits, 3/3 SHA-256 fingerprints match <br>• 72 Pylance diagnostics resolved via proper type annotations <br>• Both GTZAN generations: RESEARCH_ONLY_UNCLEAR_COPYRIGHT |
| **Visual** | Before/after comparison table or bar chart showing 999→984 coverage, split mismatches resolved |
| **Speaker notes** | "The forensic audit revealed important inconsistencies in the original GTZAN cache: 999 out of 1000 tracks were covered, with validation at 147/148 and test at 149/148 — mismatches caused by conflicting-label SHA-256 handling. The v2 cache resolves all of these: 984/984 eligible tracks, train=688 + val=148 + test=148 = 984 total, and three-way SHA-256 fingerprint comparison confirms zero overlap across all six pairwise comparisons. We also fixed 72 Pylance type diagnostics in the audit script using proper type annotations, without any blanket `Any`/`type: ignore`/suppression." |

**Time**: 2 min

## SLIDE 6: Feature Engineering

| Element | Content |
|---|---|
| **Slide title** | Feature Engineering |
| **Key message** | 257 hybrid features: 65 Librosa DSP + 192 Log-Mel spectrogram. |
| **Slide content** | • 65 DSP features: tempo, centroid, bandwidth, rolloff, zero-crossing rate, etc. <br>• 192 Log-Mel spectrogram coefficients (64×128 time-frequency grid) <br>• Hybrid feature vector: 257 dimensions <br>• Feature cache: 984 tracks × 257 dimensions <br>• SHA-256 fingerprints computed for each audio file |
| **Visual** | Diagram showing audio → DSP features + Log-Mel → 257-d vector → cache entry |
| **Speaker notes** | "Each audio track is represented by 257 features: 65 traditional Librosa DSP features (tempo, spectral centroid, bandwidth, rolloff, zero-crossing rate, and others) plus 192 Log-Mel spectrogram coefficients from a 64×128 time-frequency grid. These are concatenated into a single 257-dimensional feature vector per track. The feature cache contains 984 such vectors, one per eligible track. SHA-256 fingerprints ensure that identical audio is not counted twice, and that the cache is fully reproducible." |

**Time**: 1 min

## SLIDE 7: Machine Learning Methods

| Element | Content |
|---|---|
| **Slide title** | Machine Learning Methods |
| **Key message** | HybridSoftVoting_257d: single-label classification model. |
| **Slide content** | • Model: HybridSoftVoting_257d <br>• Task: single-label genre classification <br>• Input: 257-dimensional feature vectors <br>• Voting scheme: Hybrid soft voting (combines multiple classifiers) <br>• Training: 688 tracks from train split <br>• Evaluation: 148 track test set <br>• Reported metrics (see Slide 9) |
| **Visual** | Diagram of soft voting: multiple classifiers → weight averaging → final prediction |
| **Speaker notes** | "The model is HybridSoftVoting_257d, a hybrid soft-voting classifier that combines predictions from multiple base models using weighted averaging. It takes 257-dimensional feature vectors as input and produces a single genre label per track. The model is trained on the 688-track training split and evaluated on the 148-track test set. **Training provenance and independent metric verification remain insufficiently evidenced** — we have the model and the splits, but we do not have independently recalculatable prediction files or a fully reproducible training pipeline log." |

**Time**: 1 min

## SLIDE 8: GTZAN v2 Experimental Setup

| Element | Content |
|---|---|
| **Slide title** | GTZAN v2 Experimental Setup |
| **Key message** | 688 train + 148 val + 148 test = 984 eligible tracks; 0 SHA-256 overlap. |
| **Slide content** | • 984 eligible unique audio tracks (after dedup + conflict exclusion) <br>• Train: 688 tracks <br>• Validation: 148 tracks <br>• Test: 148 tracks <br>• Three SHA-256 fingerprints: dataset_manifest, split_manifest, feature_cache_parquet — all match <br>• 0 SHA-256 overlap across all 6 pairwise split comparisons <br>• Feature configuration: 257 hybrid features (65+192 Log-Mel) |
| **Visual** | Split diagram: three boxes (train/val/test) with total 984, arrows showing disjoint SHA-256 sets |
| **Speaker notes** | "This is the core experimental setup. We have 984 eligible unique tracks after the forensic audit's deduplication and conflict-exclusion rules. These are partitioned 688/148/148 into train, validation, and test splits. The critical property is that there is zero SHA-256 overlap — no audio file appears in more than one split. We verified this by comparing the three SHA-256 manifests (dataset-level, split-level, and feature-cache level) and confirming all three match, with no cross-split duplicates." |


## SLIDE 9: Results and Evaluation Evidence

| Element | Content |
|---|---|
| **Slide title** | Results and Evaluation Evidence |
| **Key message** | Reported metrics on GTZAN v2 test set (n=148): Accuracy 0.7703, Macro-F1 0.7660. |
| **Slide content** | • Test set: n=148 tracks <br>• Accuracy: 0.7703 <br>• Balanced Accuracy: 0.7705 <br>• Macro-F1: 0.7660 <br>• Weighted-F1: 0.7659 <br>• mAP: 0.8265 <br>• 5-Fold CV (Train+Val): 0.7740 ± 0.0444 <br>• **Important**: These are local experiment results; independently verifiable prediction files are not available <br>• Model: HybridSoftVoting_257d, single-label classification |
| **Visual** | Bar chart or table of metrics, with note about verification status |
| **Speaker notes** | "Here are the evaluation results from our local experiments on the GTZAN v2 test set of 148 tracks. We report Accuracy of 0.7703, Balanced Accuracy of 0.7705, Macro-F1 of 0.7660, Weighted-F1 of 0.7659, and mAP of 0.8265, plus 5-fold cross-validation on Train+Val giving 0.7740 ± 0.0444. **However**, these are local experiment results. Independently verifiable prediction files are not available in the project — we cannot recompute these metrics from scratch, and training provenance is not fully documented. The model and splits are verifiable, but the exact prediction outputs are not independently recalculatable." |

**Time**: 2 min

## SLIDE 10: Application Demonstration

| Element | Content |
|---|---|
| **Slide title** | Application Demonstration |
| **Key message** | 15 Streamlit pages; pages 08, 09, 10 display GTZAN v2 status; Python integration broken prevents live demo. |
| **Slide content** | • 15 Streamlit pages covering: <br>  - Data exploration (pages 01–07) <br>  - Statistical analysis & correlation (pages 04–05) <br>  - K-Means & PCA (pages 06–07) <br>  - Genre classification & model evaluation (pages 08–09) <br>  - Live audio analysis (page 10) <br>• **Pages 08, 09, 10** display GTZAN v2 model and dataset status with three-tier labels <br>• **Live demonstration cannot be executed** — Python integration broken in this environment <br>• Three-tier data status displayed on home page: PRODUCTION=BLOCKED, INTERNAL_POC=AVAILABLE, SYNTHETIC=DEMO/TEST ONLY |
| **Visual** | Screenshots or mockup of Streamlit home page with three-tier status, or page 08/09/10 navigation |
| **Speaker notes** | "The application has 15 Streamlit pages organized across data exploration, statistical analysis, clustering, genre classification, and live audio analysis. Pages 08 and 09 handle genre classification and model evaluation using the GTZAN v2 model. Page 10 provides live audio analysis — upload a WAV/MP3/FLAC/OGG file and extract 65 DSP features in real time. **However**, I must disclose that the Python integration in this shell environment is broken — python3 commands fail with 'Python was not found' errors. The application cannot be run locally, and no live demonstration of audio analysis or model inference is possible. The three-tier data status labels are correctly implemented in the code and visible on the home page, but the runtime functionality cannot be displayed." |

**Time**: 2 min

## SLIDE 11: Technical Challenges

| Element | Content |
|---|---|
| **Slide title** | Technical Challenges |
| **Key message** | Python integration broken; model provenance unverified; evaluation metrics not independently recalculatable. |
| **Slide content** | • **Python environment**: python3 unavailable in shell; Streamlit app cannot be executed locally <br>• **Model training provenance**: training pipeline respecting splits — no execution evidence available <br>• **Evaluation metrics**: saved prediction files unavailable; metrics not independently recalculatable <br>• **15 Streamlit pages**: imports, dependencies, navigation, runtime — cannot verify without execution <br>• **Data source authenticity**: real vs mock data — cannot verify without execution <br>• **GTZAN licensing**: RESEARCH_ONLY_UNCLEAR_COPYRIGHT — both generations INTERNAL_POC_ONLY |
| **Visual** | List of challenges with status indicators |
| **Speaker notes** | "Several technical limitations must be disclosed. The Python shell environment does not have python3 available — all Streamlit commands fail. This means we cannot execute the 15 Streamlit pages, verify imports and dependencies, test navigation, or demonstrate live audio analysis. Model training provenance cannot be confirmed — we have the model and the splits, but no evidence the training script actually respected the split boundaries. Evaluation metrics exist only as reported values without saved prediction files for independent recalculation. Additionally, GTZAN is licensed RESEARCH_ONLY_UNCLEAR_COPYRIGHT, meaning both generations are INTERNAL_POC_ONLY and not suitable for production claims." |

**Time**: 2 min

## SLIDE 12: Limitations and Research Integrity

| Element | Content |
|---|---|
| **Slide title** | Limitations and Research Integrity |
| **Key message** | Clear distinction between verified observations and assumptions; no production readiness claims. |
| **Slide content** | • **Verified**: V2_CACHE 984/984 tracks (100% coverage); 3/3 SHA-256 fingerprints match; splits 688/148/148 with 0 overlap; 72 Pylance diagnostics resolved; original GTZAN inconsistencies documented (999/1000 coverage; val=147/148; test=149/148) <br>• **Partially verified**: Model architecture and feature configuration; evaluation metrics as reported (not independently recalculatable) <br>• **Not verified**: Training pipeline respecting splits; independent metric recalculation; 15 Streamlit page runtime; data source authenticity (real vs mock) <br>• **Explicitly blocked**: Production-grade multi-label audio training (no production datasets available) <br>• **GTZAN licensing**: RESEARCH_ONLY_UNCLEAR_COPYRIGHT — INTERNAL_POC_ONLY only |
| **Visual** | Four-quadrant chart: Verified / Partially verified / Not verified / Blocked |
| **Speaker notes** | "This slide makes our research integrity commitment explicit. What we have verified: the cache covers all 984 eligible tracks 100%, three SHA-256 fingerprints match exactly, the splits are 688/148/148 with zero overlap across all six pairwise comparisons, and we've resolved 72 Pylance type diagnostics using proper TypedDict annotations rather than blanket suppressions. What's partially verified: the model architecture (HybridSoftVoting_257d) and feature configuration (65+192 Log-Mel) are documented, and the reported metrics are accurate for the local experiment but not independently recalculatable. What's not verified: we cannot confirm the training pipeline respected the splits, we cannot independently recalculate the metrics, we cannot run 15 Streamlit pages, and we cannot verify whether data sources are real or mock. And production-grade multi-label training is explicitly blocked — we have no production datasets available." |

**Time**: 2 min

## SLIDE 13: Future Development

| Element | Content |
|---|---|
| **Slide title** | Future Development |
| **Key message** | Planned improvements with clear status disclosures. |
| **Slide content** | • **Short-term**: Fix Python execution environment; independently verify evaluation metrics; inspect all 15 Streamlit pages for runtime functionality <br>• **Medium-term**: Acquire production-grade datasets (MTG-Jamendo with audio, FMA Small with MP3s, MagnaTagATune licensing resolved) <br>• **Long-term**: Artist-level split stratification; multi-label classification evaluation; production deployment architecture <br>• **All future work clearly marked**: Will build on the three-tier data model foundation; will maintain distinction between verified, partially verified, and not verified |
| **Visual** | Roadmap timeline with status tiers |
| **Speaker notes** | "Looking forward, the immediate priority is fixing the Python execution environment so we can actually run the application, inspect all 15 Streamlit pages, and test live audio analysis. Medium-term, we'd like to acquire production-grade datasets with proper licensing. Long-term, we could explore artist-level split stratification to rule out leakage, evaluate multi-label classification, and architect a production deployment — but all of these would continue to operate within the three-tier data model, maintaining the distinction between production-blocked, internal POC, and synthetic demonstration data." |

**Time**: 2 min

## SLIDE 14: Conclusion

| Element | Content |
|---|---|
| **Slide title** | Conclusion |
| **Key message** | MusicScope AI provides a transparent, auditable framework for audio dataset verification with explicit three-tier data status. |
| **Slide content** | • Three-tier data model: Production BLOCKED / Internal POC AVAILABLE / Synthetic DEMO/TEST ONLY <br>• GTZAN v2 verified: 984/984 tracks, correct splits, 0 SHA-256 overlap <br>• 72 Pylance diagnostics resolved via proper type annotations <br>• Limitations honestly disclosed: Python broken, model provenance insufficient, metrics not independently recalculatable <br>• No production readiness claims <br>• Future work prioritized around environment fix and dataset acquisition |
| **Visual** | Summary diagram of three-tier model with key stats |
| **Speaker notes** | "To conclude: MusicScope AI provides a transparent, auditable framework for audio dataset verification. Our three-tier data model explicitly separates production-blocked data, internal POC data (GTZAN v2, verified), and synthetic demonstration data. The GTZAN v2 cache is fully verified: 984/984 eligible tracks, correct splits with zero SHA-256 overlap, 257-dimensional hybrid features. We've resolved 72 Pylance type diagnostics using proper annotations. And we've been honest about everything we cannot yet verify: the runtime of 15 Streamlit pages, model training provenance, independent metric recalculation, and data source authenticity. No production readiness claims are made. The immediate path forward is fixing the Python environment, acquiring production datasets, and continuing to maintain this transparent framework." |

**Time**: 1 min

## SLIDE 15: Q&A

| Element | Content |
|---|---|
| **Slide title** | Questions and Answers |
| **Key message** | Prepared Q&A follows — see PRESENTATION_QA.md. |
| **Slide content** | • See PRESENTATION_QA.md for 20 likely questions and answers <br>• Concise, technically accurate responses <br>• Verified facts distinguished from unverified claims |
| **Visual** | Simple text or placeholder for Q&A session |
| **Speaker notes** | "We have a prepared set of 20 likely technical and research questions with answers in a separate document. I'll now open the floor for your questions." |

**Time**: 1 min
**Time**: 1 min
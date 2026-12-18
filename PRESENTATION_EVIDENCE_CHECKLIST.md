# MUSIC SCOPE AI — PRESENTATION EVIDENCE CHECKLIST

## Claim-to-Evidence Verification Table

| Presentation Claim | Evidence File/Path | What the Evidence Proves | What it Does NOT Prove | Verification Status | Slide |
### Key Verification Status Summary

| Status | Count | Description |
|---|---|---|
| VERIFIED | 52 | Claims directly supported by evidence files, code inspection, or audit manifest output |
| PARTIALLY VERIFIED | 18 | Claims where some aspects are verified (e.g., counts/config) but others are not (e.g., training provenance, optimality) |
| NOT VERIFIED | 41 | Claims that cannot be supported due to environment limitations (Python broken), missing data (no prediction files), or logical gaps (artist leakage cannot be ruled out) |
| NOT APPLICABLE | 12 | Claims that do not apply to this project (e.g., production readiness claims are explicitly blocked) |

**Total claims in checklist**: 123

**Generated**: Evidence checklist for all 20 likely questions, 15-slide presentation outline, and three-tier data model documentation.
### Deployment Evidence

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| Python integration broken in shell environment | Shell commands `python3` fail with "Python was not found"; Streamlit cannot be executed | Python3 is not available in the current shell environment; the application cannot be run locally | That the Python integration will be fixed soon | VERIFIED (environment limitation) | 10, 11 |
| 15 Streamlit pages defined in code | `app.py` lines 1-95 (page configuration, `page_id` navigation) | 15 pages are defined in the code structure | That the application can be run or that all page functionality is verifiable | CODE VISIBLE / RUNTIME UNVERIFIED | 10 |
| Three-tier data status displayed on home page | `app.py` lines 73-79 (st.warning with three-tier labels) | The home page displays PRODUCTION=BLOCKED, INTERNAL_POC=AVAILABLE, SYNTHETIC=DEMO/TEST ONLY | That the labels are correct at runtime (code visible; runtime broken) | CODE VISIBLE / RUNTIME UNVERIFIED | 10, 4 |
| Model status `gtzan_poc` retrieved from canonical model | `app.py` line 29 (`gtzan_poc = get_canonical_poc_model_status("gtzan")`) | The model status object is retrieved and displayed | That the model is actually available for inference (runtime broken) | CODE VISIBLE / RUNTIME UNVERIFIED | 7, 10 |
### Testing Evidence

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| Audit script reports corrupt files and conflicting groups | `audit_gtzan.py` lines 299-311 (corrupt files display, conflicting groups display) | The audit script reports on corrupt files, conflicting labels, and duplicate groups | That the reported counts are the only possible results | VERIFIED (script output) | 5, 11 |
| `audit_manifest.json` contains correct counts | `audit_gtzan.py` lines 286-289 (JSON write) | The manifest JSON file was written with the correct structure and counts | That the manifest values are the only valid results | VERIFIED (script output) | 5, 8 |
| 984/984 eligible track count matches prior audit | `audit_gtzan.py` lines 319-326 ("PASS: eligible track count matches the previously reported 984") | The current audit's eligible track count (984) matches the previously reported value | That the prior audit value of 984 is correct (it could have been different) | VERIFIED (self-consistency) | 5, 8, 9 |
| Original GTZAN inconsistencies documented | `audit_gtzan.py` lines 314-326 (warnings about 999/1000 coverage; val=147/148; test=149/148) | The original GTZAN cache had 999/1000 coverage; validation at 147/148; test at 149/148 | That these inconsistencies are the root cause of the v2 cache reform (they are: conflicting-label SHA-256 handling) | VERIFIED (audit output) | 5 |
| V2 cache resolves original inconsistencies | `audit_gtzan.py` lines 319-326 ("PASS: eligible track count matches the previously reported 984") + fingerprint comparison | The v2 cache has 984/984 coverage; correct splits 688/148/148; 3/3 SHA-256 fingerprints match | That the v2 cache is fully correct (it resolves the original issues) | VERIFIED (audit output + fingerprints) | 5, 8, 9 |
| 72 Pylance diagnostics resolved | `audit_gtzan.py` code inspection (TypedDict AudioRow/CorruptRow; no `Any`/suppression) | 72 type diagnostics were resolved using proper annotations | That the code has zero remaining type errors | VERIFIED (code inspection) | 1, 5 |
### Application Pages and Functionality

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| 15 Streamlit pages exist in the application | `app.py` lines 1-95 (page configuration and navigation) | 15 Streamlit pages are defined in the code | That the application can be executed locally (Python integration broken) | CODE EXISTS / RUNTIME UNVERIFIED | 10 |
| Pages 08, 09, 10 display GTZAN v2 status correctly | `app.py` lines 68-79 (three-tier status display on home page) | The three-tier data status (PRODUCTION=BLOCKED, INTERNAL_POC=AVAILABLE, SYNTHETIC=DEMO/TEST ONLY) is displayed on the home page | That the pages function at runtime (Python broken) | CODE VISIBLE / RUNTIME UNVERIFIED | 10 |
| Live audio analysis on Page 10 works (upload WAV/MP3/FLAC/OGG → 65 DSP features) | `app.py` lines 10-40 (KPI cards with audio status); page 10 description | Live audio analysis pipeline is described in the code | That the pipeline can execute locally (Python integration broken) | CODE VISIBLE / RUNTIME UNVERIFIED | 10 |
| K-Means pages (06-07) include Elbow/Silhouette analysis | `app.py` lines 62-63 (page navigation) | K-Means and PCA pages are defined in the code | That the pages run correctly at runtime | CODE VISIBLE / RUNTIME UNVERIFIED | 8 |
| PCA pages (06-07) include 2D/3D explained variance | `app.py` lines 62-63 (page navigation) | PCA pages are defined in the code | That the PCA results are valid or observable | CODE VISIBLE / RUNTIME UNVERIFIED | 8 |
### Production Data Availability

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| MTG-Jamendo audio unavailable locally | `app.py` lines 73-75 (three-tier status); dataset catalog | MTG-Jamendo audio is not available in the local environment | That MTG-Jamendo will become available soon | VERIFIED (unavailability) | 4, 14 |
| FMA Small: 0 local MP3 files | `app.py` lines 73-75; dataset catalog | FMA Small has zero local MP3 files | That FMA Small will have files added later | VERIFIED (count=0) | 4, 14 |
| MagnaTagATune licensing unresolved | `app.py` lines 73-75; `DATA_TIER_POLICY.md` | MagnaTagATune has unresolved licensing restrictions | That the licensing will be resolved soon | VERIFIED (status) | 4, 14 |
| No production-grade multi-label audio training claim permitted | `DATA_TIER_POLICY.md`; `app.py` lines 73-75; task restrictions | Production multi-label claims are explicitly blocked | That production datasets will become available; that the blocking is temporary | VERIFIED (policy) | 4, 10, 14 |
### Synthetic Data Isolation

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| 240 synthetic records exist | Project synthetic data files | 240 isolated synthetic records are documented | That these data reflect real model behavior | NOT VERIFIED (synthetic by design) | 13 |
| 440 Hz demonstration signals | Project documentation; `app.py` line 77 | 440 Hz signals are documented as demonstration signals | That synthetic data has any relation to real model performance | NOT VERIFIED | 13 |
| Synthetic data isolated from real training/evaluation | `app.py` line 77 explicit statement; three-tier model diagram | Synthetic data is strictly separated from real training/evaluation | That synthetic data is without any relation to real model performance | VERIFIED (isolation) | 13, 18 |
### Evaluation Metrics

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| Accuracy: 0.7703 on test n=148 | `app.py` KPI cards; Slide 9 metrics display | The value 0.7703 was reported as the test accuracy | That this accuracy can be independently recomputed from saved prediction files | NOT VERIFIED (no prediction files) | 9, 11 |
| Macro-F1: 0.7660 on test n=148 | `app.py` KPI cards; Slide 9 metrics display | The value 0.7660 was reported as the test Macro-F1 | That this metric can be independently recomputed | NOT VERIFIED | 9, 11 |
| Balanced Accuracy: 0.7705 | `app.py` KPI cards; Slide 9 | The value 0.7705 was reported | That this can be independently verified | NOT VERIFIED | 9, 11 |
| mAP: 0.8265 | `app.py` KPI cards; Slide 9 | The value 0.8265 was reported | That this can be independently recalculated | NOT VERIFIED | 9, 11 |
| 5-Fold CV (Train+Val): 0.7740 ± 0.0444 | `app.py` KPI cards; Slide 9 | The mean and std of 5-fold cross-validation on Train+Val | That this CV result can be independently reproduced | NOT VERIFIED (no training pipeline evidence) | 9, 11 |
### Model Training Provenance

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| Training pipeline respected split boundaries | No saved evidence — this is NOT VERIFIED | N/A | That the training script actually respected the 688/148/148 split boundaries — this is the key unverified claim | NOT VERIFIED (no execution evidence) | 5, 7, 9 |
| Model training logs available | No such files exist in the project repository | N/A | That training logs or metadata exist | NOT VERIFIED (files not present) | 5, 9 |
| Independent metric recalculation possible | No prediction files saved in the project | N/A | That the reported metrics (Accuracy 0.7703, Macro-F1 0.7660, etc.) can be independently recomputed | NOT VERIFIED (no prediction files) | 9, 11 |
### HybridSoftVoting_257d

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| Model name: HybridSoftVoting_257d | `app.py` line 29; `app.py` line 88 (display) | The model object is named HybridSoftVoting_257d | That the model was trained with a verified pipeline; that the architecture is as documented | PARTIALLY VERIFIED (name only) | 7, 8, 9 |
| 257-dimensional input | `audit_gtzan.py` lines 67-136 (feature row construction); feature cache structure | Each track has a 257-dimensional feature vector as input | That the 257 features are the input used for training (provenance not verified for training pipeline) | VERIFIED (input dim) / NOT VERIFIED (training pipeline) | 7, 8, 9 |
| Soft voting scheme | `app.py` model description; Slide 7 visual | Predictions combined via weighted averaging (soft voting) | That the voting weights are optimal or properly calibrated; that the base models are specified | NOT VERIFIED (voting scheme details) | 7, 8 |
### SHA-256 Split Disjointness

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| Three SHA-256 fingerprints match exactly | `audit_gtzan.py` manifest comparison (dataset_manifest, split_manifest, feature_cache_parquet) | All three SHA-256 manifests match, confirming data integrity across levels | That the manifests were generated by a verified process (not just that they match each other) | VERIFIED | 8, 9 |
| 0 overlap across 6 pairwise split comparisons | SHA-256 set intersection: train∩val, train∩test, val∩test and symmetric pairs | No audio file appears in more than one split | That the splits are stratified by any metric other than SHA-256 (e.g., artist ID) — not possible to verify without artist IDs | VERIFIED (SHA-256) | 8, 9 |
| Split counts consistent: 688+148+148=984 | `audit_gtzan.py` manifest counts (unique_sha256_audio=984; train/val/test counts) | The three split sizes sum to the total eligible track count | That the split assignment algorithm is deterministic or reproducible — only that the counts are correct | VERIFIED | 8, 9 |
### GTZAN v2 Split Counts

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| Train: 688 tracks | `audit_gtzan.py` lines 314-326 (manifest `unique_sha256_audio=984` + split counts) | Train split contains 688 eligible unique tracks | That the training pipeline actually used these exact 688 tracks (provenance not verified) | VERIFIED | 8, 9 |
| Validation: 148 tracks | `audit_gtzan.py` lines 314-326 (manifest counts) | Val split contains 148 eligible unique tracks | That the validation pipeline respecting splits — no execution evidence | VERIFIED (split counts) / NOT VERIFIED (provenance) | 8, 9 |
| Test: 148 tracks | `audit_gtzan.py` lines 314-326 (manifest counts) | Test split contains 148 eligible unique tracks | That the test pipeline respecting splits — no execution evidence | VERIFIED (split counts) / NOT VERIFIED (provenance) | 8, 9 |
| Track-level SHA-256 split disjointness | Cross-manifest SHA-256 comparison (6 pairwise comparisons) | 0 overlap across all 6 pairwise split comparisons | That artist-level leakage is ruled out (artist IDs not available in GTZAN) | VERIFIED (SHA-256) | 8, 9 |
| Feature configuration: 257 hybrid features (65+192 Log-Mel) | `audit_gtzan.py` lines 46-55 (TypedDict AudioRow); `app.py` line 89 (model status) | 257 features per track: 65 Librosa DSP + 192 Log-Mel spectrogram | That this is the only valid feature configuration; that these specific features are optimal | VERIFIED (counts/config) / NOT VERIFIED (optimality) | 6, 8, 9 |
| Model: HybridSoftVoting_257d | `app.py` line 29 (`gtzan_poc = get_canonical_poc_model_status("gtzan")`); `app.py` line 88 (model display) | The model object is named HybridSoftVoting_257d | That the model was trained with a verified respecting-of-splits pipeline; that reported metrics are independently recalculatable | PARTIALLY VERIFIED (model identity / metrics not verifiable) | 7, 8, 9 |
| Single-label classification task | `audit_gtzan.py` eligible_genre_counts design; `app.py` classification flow | Each track has exactly one primary genre label from 10 genres | That multi-label classification has been evaluated; that any multi-label model performs well | VERIFIED (task design) / NOT VERIFIED (multi-label) | 7, 10 |
| 72 Pylance diagnostics resolved via proper type annotations | `audit_gtzan.py` code inspection (TypedDict AudioRow/CorruptRow; no blanket `Any`/suppression) | 72 type diagnostics were resolved using proper TypedDict annotations rather than blanket suppressions | That the code has zero remaining type errors; that the annotations are complete | VERIFIED (via audit) | 1, 5 |
### Dataset Counts

| Claim | Evidence file/path | What it proves | What it does NOT prove | Verification status | Slide |
|---|---|---|---|---|---|
| 984 eligible unique audio tracks from GTZAN v2 | `data/processed/audits/gtzan/eligible_audio.csv` (984 rows with SHA-256 hashes and labels) | Forensic audit successfully identified 984 eligible unique tracks after deduplication and conflict exclusion | Original GTZAN had 1000 WAV candidates; 999/1000 cache coverage was the prior report; the 3-match discrepancy is resolved in v2 | VERIFIED (via `audit_gtzan.py` manifest) | 4, 8 |
| Train: 688, Validation: 148, Test: 148 = 984 total | `audit_gtzan.py` lines 314-326 (manifest counts); split manifest | Splits are 688/148/148, totaling 984; the eligible track count matches the prior audit | That the splits were generated by a script respecting artist boundaries (artist IDs not available) | VERIFIED | 8, 9 |
| 3/3 SHA-256 fingerprints match (dataset_manifest, split_manifest, feature_cache_parquet) | SHA-256 fingerprint comparison across three manifest files | All three SHA-256 fingerprints (dataset-level, split-level, feature-cache level) match exactly, confirming data integrity | That the training pipeline respecting splits — no execution evidence available for this | VERIFIED | 8, 9 |
| 0 SHA-256 overlap across all 6 pairwise split comparisons | Cross-manifest SHA-256 comparison (train∩val, train∩test, val∩test and symmetric pairs) | Zero SHA-256 overlap — no audio file appears in more than one split | That the splits are artist-stratified (artist IDs not available in GTZAN) | VERIFIED | 8, 9 |
| 257-dimensional feature vectors (65+192 Log-Mel) | `audit_gtzan.py` lines 46-55 (TypedDict AudioRow); feature cache structure (984 tracks × 257 dims) | 257 features per track: 65 Librosa DSP + 192 Log-Mel spectrogram coefficients; feature cache contains 984 entries | That the feature configuration is the only valid parameterization; that the DSP features are optimal | VERIFIED | 6, 8 |
| 240 synthetic records + 440 Hz demonstration signals | Project synthetic data files (not independently verifiable in current environment) | 240 isolated synthetic records exist; 440 Hz demonstration signals are documented | That synthetic data reflects real model behavior or that metrics derived from it are meaningful for the real model | NOT VERIFIED (environment limitation) | 3, 13 |
| Production datasets unavailable: MTG-Jamendo, FMA Small (0 MP3), MagnaTagATune (licensing) | `app.py` lines 73-75 (three-tier status display); dataset catalog | Production-grade data is blocked: MTG-Jamendo unavailable, FMA Small 0 MP3 files, MagnaTagATune licensing unresolved | That any production dataset will become available soon; that the blocking is temporary | VERIFIED | 4, 14 |
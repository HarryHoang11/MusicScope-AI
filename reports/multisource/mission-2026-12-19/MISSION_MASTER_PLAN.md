# MusicScope AI — Mission Master Plan (19 December 2026 Presentation Milestone)

**Repository:** `D:\CSA\MusicScope AI`  
**Branch / Baseline HEAD:** `phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`  
**Mission Start Date:** `2026-12-13` (Deadline: Saturday, `2026-12-19`)  
**Protected Assets (Immutable):**
- `dist/MusicScope_AI_Complete.zip` (`1,500,082` bytes; SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`)
- `dist/MusicScope_AI_SHA256.txt` (`94` bytes; SHA-256 `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243`)

---

## Priority-Ordered Execution Roadmap (`P0` -> `P6`)

| Priority | Phase | Objective & Strict Gate | Target Outputs |
|---|---|---|---|
| **P0** | Phase 0 | Preflight, full codebase/schema audit, fix verified HIGH/MEDIUM defects in `canonical_schema_v2.py`, verify regression suite (`pytest` + `compileall`) | Hardened `canonical_schema_v2.py`, `test_canonical_schema_v2.py`, `PHASE_0_*.md` |
| **P1** | Phase 1 | Real filesystem inventory across GTZAN, FMA Small, MagnaTagATune, MTG-Jamendo; verify decodable files, duplicates, license/provenance boundaries; lock primary dataset decision | Verified dataset manifests & `PHASE_1_*.md` |
| **P1** | Phase 2 | Canonical Schema v2 migration pipeline emitting reconciled canonical records, quarantined/rejected tables, migration manifest, deterministic SHA provenance; wire `FORBIDDEN_MODEL_COLUMNS` | Schema v2 migration pipeline & artifacts (`discovered -> parsed -> validated -> eligible -> rejected -> quarantined`), `PHASE_2_*.md` |
| **P2** | Phase 3 | Three-layer deduplication (Layer 1 exact byte SHA-256 + conflict quarantine, Layer 2 near-duplicate acoustic distance diagnostic log, Layer 3 explicit lack-of-artist-ID documentation) & stratified leakage-safe splits | Canonical post-dedup split manifests & `PHASE_3_*.md` |
| **P3** | Phase 4 | Feature cache migration keyed by `(audio_sha256, extractor_fingerprint)`, decoupled from labels/splits, atomic Parquet/NPZ writes, strict numerical finiteness & Mel tensor alignment | Rebuilt v2 feature cache & `PHASE_4_*.md` |
| **P4** | Phase 5 | Reproducible real-data single-label GTZAN training (dummy prior baseline + lightweight tabular + Mel summary models, CV + bootstrap CIs + held-out test comparison, SHA-256 model provenance) under `models/experiments/` (internal POC isolated from `models/trained/`) | Newly trained experiment bundle, provenance JSON, comparison & `PHASE_5_*.md` |
| **P5** | Phase 6 | Verify strict real vs synthetic data separation across pipelines and banners (`REAL DATA — GTZAN (INTERNAL POC)` vs `SYNTHETIC DATA — DEMONSTRATION ONLY`) | `PHASE_6_*.md` |
| **P6** | Phase 7 | Surgical integration of verified v2 dataset status, experiment model provenance, and real-vs-synthetic separation into Streamlit pages without breaking existing functionality | Integrated UI/services + `PHASE_7_*.md` |
| **P6** | Phase 8 | End-to-end regression suite, compileall, `git diff --check`, presentation QA checklist, reproducible demo walkthrough, protected ZIP re-verification, `MISSION_FINAL_REPORT.md` | Full test verification & final verdict |

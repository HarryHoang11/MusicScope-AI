# Phase 2A.4 — Owner Decision Matrix

## Decision rule

This is a disposition aid, not a legal opinion. Each of the 19 held members remains `OPEN`; none is approved merely because its content is aggregate, metadata-only, locally documented, or present in an archive. Sizes and SHA-256 values below are from the existing Phase 2A.3 archive manifest and were matched to the inspected archive. No source artifact was altered.

## 19 held archive entries

| # | Archive member | Class | Size (bytes) / SHA-256 | Observed content and source lineage | Missing evidence / owner action | Release disposition |
|---:|---|---|---|---|---|---|
| 1 | `data/manifests/mtg_jamendo_manifest.json` | HOLD_LICENSE | 1,406 / `6b25c161ef9ed1a74229ac14116d6e923b4a274492ec62b3af5b536dad795271` | Dataset-specific aggregate counts, source hashes and pilot status; no audio or full track rows. Project records metadata as CC BY-NC-SA 4.0; individual audio has separate terms. | Bind this exact manifest hash to its inputs and generator; establish artifact-specific redistribution basis, required attribution/NC/SA notices, and owner/rights-holder approval. | **OPEN — HOLD_LICENSE** |
| 2 | `data/manifests/magnatagatune_manifest.json` | HOLD_LICENSE | 1,519 / `4b4b1fbaa19054ef38a5b0fbdf103a7b67006116b246ebbf9303d3c195f5d48f` | Aggregate metadata manifest; no audio. Local registry describes research-only use, while `LICENSE_MATRIX.md` makes broader CC BY-NC-SA / “Audio + CSVs OK” statements. | Obtain authoritative artifact-level terms and resolve the local documentation conflict; verify counts/lineage, notices and redistribution rights. | **OPEN — HOLD_LICENSE** |
| 3 | `data/manifests/fma_small_manifest.json` | HOLD_LICENSE | 1,206 / `5a303562d2e4a10ab2b8fc61c504bb529f6e6473d3e4b03fdc98922f8e4443c0` | Aggregate FMA metadata manifest; local records describe metadata as CC BY 4.0 and audio as separately licensed per track. | Identify source snapshot and generation inputs; confirm the exact metadata terms apply to this manifest and its derived fields; supply attribution and owner/rights-holder disposition. | **OPEN — HOLD_LICENSE** |
| 4 | `data/splits/split_audit.json` | HOLD_PROVENANCE | 16,757 / `b39a635146dcc88a41471af22a14222581fe531e7c859d099b973d62040403ad` | Derived split analysis with MTG IDs/checksums. ID/artist partition checks pass, but cross-split hash checks are warnings; `PASS` is not hash-level independence. | Bind to exact inputs and algorithm/version; document ID/hash exposure and license basis; resolve checksum-collision findings; approve inclusion or exclude. | **OPEN — HOLD_PROVENANCE** |
| 5 | `notebooks/01_dataset_exploration.ipynb` | HOLD_PROVENANCE | 81,332 / `876ab8b2990238af98cb646a2f1b514d09d96d2524bb19c1af973ed46bd5700a` | Notebook code plus cached MTG-derived aggregate tables/chart; uses local catalog, license-summary and split-audit utilities. | Cell-level input/output lineage, reproducible environment, redacted path review, license/attribution/SA analysis for cached outputs, and owner approval; otherwise exclude cached output or the notebook. | **OPEN — HOLD_PROVENANCE** |
| 6 | `outputs/charts/01_dataset_overview.png` | HOLD_PROVENANCE | 92,330 / `941ae0b21f7062b98d6eb56918f3bd16b6775b6ed68ed2b28a983fdf0175c43f` | MTG-derived aggregate overview; visually includes metadata, genre-split, license and pilot counts. | Source snapshot, exact chart generator/input hash, reproducible count definitions, and artifact-specific permission/attribution. | **OPEN — HOLD_PROVENANCE** |
| 7 | `outputs/charts/02_genre_distribution.png` | HOLD_PROVENANCE | 128,560 / `8c4dd6b1783ec54ab6b4a43c13b637601eed8eb08da32811c686d168aad1f3b9` | MTG-derived genre aggregate chart. | Generator/input lineage, count definitions, artifact-specific license/attribution/SA review, and approval. | **OPEN — HOLD_PROVENANCE** |
| 8 | `outputs/charts/03_artist_distribution.png` | HOLD_PROVENANCE | 68,117 / `56dc2ab355b5aba6d3ac6ffd062c6351d40d55455ad2e50cfaabec18e2a47f31` | MTG-derived artist aggregate chart. | Generator/input lineage, assess whether labels/identifiers are exposed, artifact-specific rights/notice review, and approval. | **OPEN — HOLD_PROVENANCE** |
| 9 | `outputs/charts/04_license_distribution.png` | HOLD_PROVENANCE | 89,493 / `58b5ff246e0881ed3ab4d70b176f910c6dd40dc2f4ceecf0f15416004de4487d` | MTG license-category aggregate chart. Visually groups NC and other license categories under a “valid non-commercial” treatment that may obscure distinct conditions. | Correct/approve the classification explanation in a separately authorized change; verify source license mapping, chart lineage, notices and redistribution basis. Do not infer permission from “eligible”. | **OPEN — HOLD_PROVENANCE** |
| 10 | `outputs/charts/05_tag_frequency.png` | HOLD_PROVENANCE | 137,638 / `43df115b8c2660adec6b28eb281ec61ef9b2b8f0c5e4af54e3c95c0aa6c6d76f` | MTG-derived tag-frequency aggregate. | Input and transform hashes, label/population definitions, artifact-specific attribution/license review and approval. | **OPEN — HOLD_PROVENANCE** |
| 11 | `outputs/charts/06_multilabel_distribution.png` | HOLD_PROVENANCE | 83,627 / `b5e0cf2c7f2b68bebba214c389f216a93547196f0b02d33b84c75d55bbe4484a` | MTG-derived multi-label distribution aggregate. | Input and transform hashes, denominator/label definitions, artifact-specific attribution/license review and approval. | **OPEN — HOLD_PROVENANCE** |
| 12 | `outputs/exports/research_provenance.json` | HOLD_PROVENANCE | 582 / `87482029768b1d57435db8ddc73ce661ce253c0f369d6e68da1cc6c9ef260b35` | Derived provenance record naming MTG source/commit and using an ambiguous `eligible_licenses` count of 36,664. | Map every exported field to snapshot, transform and artifact; clarify population; review path disclosures, license/attribution and owner approval. | **OPEN — HOLD_PROVENANCE** |
| 13 | `outputs/reports/dataset_overview.md` | HOLD_PROVENANCE | 1,035 / `77dba79c84f2926e2c91cff8195b8f2c7a4eef66f756f4102d0fa3b8cff7967f` | Generated aggregate report; local provenance records generation at `2026-11-28T08:09:27.940513+00:00`; it claims 55,609 metadata rows and 36,664 eligible rows matched to 55,701 license records. | Generator/input hashes and clear count definitions; artifact-level rights, notices and review of all public claims. | **OPEN — HOLD_PROVENANCE** |
| 14 | `outputs/reports/final_research_report.html` | HOLD_PROVENANCE | 6,797 / `95d1dbd2f6ef289b8626fac3601d871ef86d956ed1cfb4c6bdc4d80376a606b7` | Generated MTG-derived report; source run is associated with the 2026-11-28 research reports and states audio/model work is blocked. | Exact generator/input lineage, count reconciliation, artifact-specific rights/attribution, HTML asset inspection and approval. | **OPEN — HOLD_PROVENANCE** |
| 15 | `outputs/reports/final_research_report.md` | HOLD_PROVENANCE | 6,181 / `e751db278b2924d110947051f98723fe933f932bda1b73dfe9a76b2b045ddb1c` | Generated MTG-derived report; claims 55,609 metadata rows and 36,728 eligible license records; states audio/model work is blocked. | Exact generator/input lineage, distinguish full license population from catalog intersection, artifact-specific rights/attribution, and approval. | **OPEN — HOLD_PROVENANCE** |
| 16 | `outputs/tables/verified_license_distribution.csv` | HOLD_PROVENANCE | 135 / `aac90d222d912f6f6d45b2441cd11becfed89d36d5d2a4496ca646704a045c5d` | MTG-derived aggregate license table. | Data-generation lineage, license category definitions, artifact-specific permission and required notices; “verified” is not a redistribution approval. | **OPEN — HOLD_PROVENANCE** |
| 17 | `outputs/tables/verified_top_genres.csv` | HOLD_PROVENANCE | 242 / `a9d26ef1480059545d79eda5d6b2c1d4cf47d4b76aef00dfa9f969aa8244a0f4` | MTG-derived top-genre aggregate table. | Generator/input hashes, population/threshold definitions, license/attribution/SA review and approval. | **OPEN — HOLD_PROVENANCE** |
| 18 | `outputs/tables/verified_top_instruments.csv` | HOLD_PROVENANCE | 251 / `65da803fa6d637f5e726805c3939816d35e687a5035cba8431a54d41aacaa3aa` | MTG-derived top-instrument aggregate table. | Generator/input hashes, population/threshold definitions, license/attribution/SA review and approval. | **OPEN — HOLD_PROVENANCE** |
| 19 | `outputs/tables/verified_top_moodthemes.csv` | HOLD_PROVENANCE | 222 / `a6540441c89d4e110a9d44317f8c218e50a16cf44ad6ce6b032826d3db63ccfd` | MTG-derived mood/theme aggregate table. | Generator/input hashes, population/threshold definitions, license/attribution/SA review and approval. | **OPEN — HOLD_PROVENANCE** |

## 77 `INTERNAL_ONLY` members — current disposition: exclude

The archive manifest has 77 internal-only paths. All remain excluded from a public candidate as-is. Any later public disposition requires a separate content review, redaction where appropriate, and owner approval; merely appearing in this inventory is not approval.

### Workflow and local-environment records (2)

- `.github/modernize/canvas-musicscope-phase-2a1.json`
- `data/manifests/audio_channel_probe.json`

### Planning, access, and project-specific documents (9)

- `ACCEPTANCE_CRITERIA.md`
- `BACKUP_DATASET_AUDIT.md`
- `BACKUP_DATASET_IMPLEMENTATION_REPORT.md`
- `DATASET_CARD.md`
- `docs/MTG_DATASET_ACCESS_REQUEST.md`
- `docs/PHASE2_PLAN.md`
- `docs/USER_GUIDE.md`
- `PROJECT_SPEC.md`
- `RESEARCH_PLAN.md`

### Unverified generated status reports (5)

- `outputs/reports/clustering_report.md`
- `outputs/reports/exploratory_analysis.md`
- `outputs/reports/model_evaluation_report.md`
- `outputs/reports/pca_report.md`
- `outputs/reports/statistical_analysis.md`

### Internal audit, release, and workflow reports (61)

- `reports/archive_readiness_audit.json`
- `reports/audio_validation.md`
- `reports/figures/.gitkeep`
- `reports/FINAL_GITHUB_RELEASE_EXECUTION.json`
- `reports/FINAL_GITHUB_RELEASE_EXECUTION.md`
- `reports/FINAL_STAGED_RELEASE_AUDIT.json`
- `reports/FINAL_STAGED_RELEASE_AUDIT.md`
- `reports/FINAL_VIETNAMESE_RELEASE_READINESS.md`
- `reports/GITHUB_RELEASE_READINESS.json`
- `reports/GITHUB_RELEASE_READINESS.md`
- `reports/license_audit.md`
- `reports/MASTER_IMPLEMENTATION_BASELINE.md`
- `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md`
- `reports/metadata_audit.md`
- `reports/metrics/.gitkeep`
- `reports/multisource/ARCHITECTURE_PROPOSAL.md`
- `reports/multisource/IMPLEMENTATION_ROADMAP.md`
- `reports/multisource/LICENSE_MATRIX.md`
- `reports/multisource/phase-2a/PHASE_2A1_ENVIRONMENT_DIAGNOSTIC.md`
- `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md`
- `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md`
- `reports/multisource/PHASE_0_AUDIT.md`
- `reports/multisource/PHASE_2A_BASELINE.md`
- `reports/multisource/PHASE_2A_EXECUTION_REPORT.md`
- `reports/multisource/RISK_REGISTER.md`
- `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md`
- `reports/multisource/STORAGE_ESTIMATES.md`
- `reports/PHASE2_1_FINAL_REPORT.md`
- `reports/PHASE2_2_FINAL_REPORT.md`
- `reports/PHASE2_FINAL_REPORT.md`
- `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json`
- `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md`
- `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.json`
- `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.md`
- `reports/PHASE5_VISUAL_QA_AUDIT.json`
- `reports/PHASE5_VISUAL_QA_AUDIT.md`
- `reports/PHASE6_LISTENER_TRENDS_AUDIT.json`
- `reports/PHASE6_LISTENER_TRENDS_AUDIT.md`
- `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.json`
- `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md`
- `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.json`
- `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.md`
- `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.json`
- `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.md`
- `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.json`
- `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.md`
- `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.json`
- `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.md`
- `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.json`
- `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.md`
- `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.json`
- `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md`
- `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json`
- `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md`
- `reports/pilot_integrity_audit.md`
- `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json`
- `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md`
- `reports/STREAMLIT_DEPLOYMENT_AUDIT.json`
- `reports/STREAMLIT_DEPLOYMENT_AUDIT.md`
- `reports/VIETNAMIZATION_AUDIT.json`
- `reports/VIETNAMIZATION_AUDIT.md`

## Decisions that cannot be made by this audit

1. Whether any held dataset-derived file may be redistributed, and under which license/notice terms.
2. Whether the MagnaTagATune source terms support the claims in the local matrix and manifest.
3. Whether a project software license will be issued and who has authority to approve it.
4. Whether any internal report or workflow artifact should be sanitized for public release.
5. Whether the potential absolute-path matches in the seven provisional candidate members are benign examples or must be removed.

**No owner decision is recorded as approved.**

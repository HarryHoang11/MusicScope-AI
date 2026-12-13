# Phase 2A.6 — Redacted Disclosure Scan

## Scope, rule set and reproducibility

This scan reads archive entries in place; it does not extract or modify the ZIP. Archive SHA-256 at scan time: `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`. Scope: all 273 archive entries; 246 text-like entries (extensions `.md`, `.txt`, `.csv`, `.json`, `.yaml`, `.yml`, `.py`, `.toml`, `.html`, `.htm`, `.css`, `.js`, `.xml`, `.ini`, `.cfg`, `.sh`, `.ipynb`, `.sql`, `.rst`, `.bat`, `.ps1`, and basename `.gitignore`), totaling 2,201,363 uncompressed bytes. The remaining 27 entries are non-text/empty placeholder entries and were not parsed as text.

Rule set ID: `MUSICScope-DisclosureScan-2.6.1` using .NET regular expressions over UTF-8-decoded archive member text, one-based physical line numbers. For path rules, `http://` and `https://` URL tokens are first replaced with `[URL]`; `file:` URIs are retained. Notebook files are scanned as their archived JSON text, so locations are physical JSON lines rather than notebook cell indices. Results are deduplicated by relative archive path, physical line, and category.

| Category | Pattern / semantics |
|---|---|
| `ABS_WINDOWS` | `(?<![A-Za-z0-9:/])[A-Za-z]:[\\/][^\s"'<>|,;]+` |
| `FILE_URI_WINDOWS` | `(?i)file://+/?[A-Za-z]:[\\/][^\s"'<>|,;]+` |
| `USER_PROFILE_COMPONENT` | `(?i)(?:^|[\\/])(?:Users|Documents and Settings)[\\/]+[^\\/\s"']+` |
| `ABS_POSIX` | `(?<![\w:])/(?:home|Users|mnt|tmp|workspace|workspaces|var)/[^\s"'<>|,;]+` |
| `CREDENTIAL_ASSIGNMENT_*` | Quoted assignment to `api_key`, `access_token`, `auth_token`, `token`, `password`, `secret`, or `client_secret`; matching values were inspected in memory only, never emitted. Placeholder-like values would be classified separately. |
| `TOKEN_API_SHAPE` | Common GitHub, OpenAI-style, Google API-key, AWS access-key, JWT, or bearer-token shapes; candidate values are never emitted. |

This lexical scan is a detector, not a proof of secret exposure or absence. It cannot recognize every credential, every path syntax, encoded/obfuscated content, or binary payload. It reports no matched values. Earlier 36/49/55 path totals used undocumented or different scopes and cannot be directly reconciled to this run.

## Summary

| Category | Locations | Files | Verification |
|---|---:|---:|---|
| `ABS_WINDOWS` | 129 | 55 | `VERIFIED` as regex matches; each requires context review |
| `FILE_URI_WINDOWS` | 39 | 9 | `VERIFIED` as regex matches; each requires context review |
| `USER_PROFILE_COMPONENT` | 32 | 4 | `VERIFIED` as component matches; likely local-profile disclosure; values withheld |
| `ABS_POSIX` | 1 | 1 | `VERIFIED` as a regex match; likely test fixture, not a local profile |
| Credential assignment / token shape | 0 | 0 | No match under the documented patterns only |
| **Total** | **201** | — | Unique path/line/category locations; categories may overlap at a physical line |

All seven files from the Phase 2A.5 targeted scan are present in the archive and their current worktree SHA-256 values match the archived copies. None matched the path/profile/credential/token patterns in this run:

| Target | SHA-256 | Result |
|---|---|---|
| `notebooks/02_audio_feature_analysis.ipynb` | `d547a10931e06ea1ab2a122e85e272f6dcd7e7673e00972502c9637c4fe5a30a` | No match |
| `notebooks/03_statistical_analysis.ipynb` | `7bf536abe516eeb19c13c00de641e6e8a033f9db373abe2183007df362d6fbf7` | No match |
| `notebooks/04_clustering_and_pca.ipynb` | `ba1a81d2bdf63a2349dd43d271d8527664464a922ad5c35e5af63177153f0916` | No match |
| `notebooks/05_genre_classification.ipynb` | `1bb563272107f0725086da84ba24e1b7599b6f4c8e7eae4472ec7694e5c4c4b5` | No match |
| `scripts/build_notebooks.py` | `39cf378c1aa59c90bd7d5fdce7f337b2dab0ec246dceba58038349e0d7ffebbf` | No match |
| `src/ingestion/licenses.py` | `30989013061379b1d6eb62be9d7f2b01156ead51eea4ab48ac612e86089fa694` | No match |
| `src/services/research_report_generator.py` | `fc809102927ec224545267ed4499c525c1aff008d63cbef96c222269b70fe5e7` | No match |

## Redacted findings

The table gives relative archive path, physical line numbers, category and context status only. No path, profile name, credential, token or matched line content is reproduced.

| Relative archive path | Category | Line(s) | Verification / context |
|---|---|---|---|
| `.github/modernize/canvas-musicscope-phase-2a1.json` | `ABS_WINDOWS` | 4 | Path-like value; internal workflow metadata, review before any publication |
| `BACKUP_DATASET_AUDIT.md` | `ABS_WINDOWS` | 3 | Path-like value in internal backup/audit document |
| `BACKUP_DATASET_IMPLEMENTATION_REPORT.md` | `ABS_WINDOWS` | 4 | Path-like value in internal backup/audit document |
| `data/manifests/fma_small_manifest.json` | `ABS_WINDOWS` | 9, 16 | Local path fields; keep internal unless sanitized |
| `data/manifests/magnatagatune_manifest.json` | `ABS_WINDOWS` | 9, 16 | Local path fields; keep internal unless sanitized |
| `data/manifests/mtg_jamendo_manifest.json` | `ABS_WINDOWS` | 8, 13, 18 | Local path fields; keep internal unless sanitized |
| `docs/USER_GUIDE.md` | `ABS_WINDOWS` | 5 | Path-like value; internal classification remains |
| `PROJECT_SPEC.md` | `ABS_WINDOWS` | 135 | Path-like value; internal classification remains |
| `PROJECT_SPEC.md` | `FILE_URI_WINDOWS` | 85, 145 | File-URI examples/references; inspect context before publication |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.json` | `ABS_WINDOWS` | 5 | Internal execution metadata |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.md` | `ABS_WINDOWS` | 5, 17 | Internal execution report |
| `reports/FINAL_STAGED_RELEASE_AUDIT.json` | `ABS_WINDOWS` | 5, 8 | Internal audit metadata |
| `reports/FINAL_STAGED_RELEASE_AUDIT.md` | `ABS_WINDOWS` | 4, 11 | Internal audit report |
| `reports/FINAL_VIETNAMESE_RELEASE_READINESS.md` | `ABS_WINDOWS` | 4 | Internal readiness report |
| `reports/GITHUB_RELEASE_READINESS.json` | `ABS_WINDOWS` | 5, 7 | Internal readiness metadata |
| `reports/GITHUB_RELEASE_READINESS.md` | `ABS_WINDOWS` | 4 | Internal readiness report |
| `reports/MASTER_IMPLEMENTATION_BASELINE.md` | `ABS_WINDOWS` | 4, 9 | Internal planning/baseline report |
| `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md` | `ABS_WINDOWS` | 3, 23 | Internal implementation report |
| `reports/multisource/LICENSE_MATRIX.md` | `ABS_WINDOWS` | 30 | Internal license analysis; not legal clearance |
| `reports/multisource/PHASE_0_AUDIT.md` | `ABS_WINDOWS` | 4 | Internal audit |
| `reports/multisource/PHASE_2A_BASELINE.md` | `ABS_WINDOWS` | 4, 9, 10, 11, 12, 33 | Internal baseline |
| `reports/multisource/PHASE_2A_EXECUTION_REPORT.md` | `ABS_WINDOWS` | 5, 18, 69, 81 | Internal execution report |
| `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md` | `ABS_WINDOWS` | 5, 112, 113 | Internal review |
| `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md` | `FILE_URI_WINDOWS` | 21, 41, 67, 86 | File-URI references; inspect before publication |
| `reports/multisource/phase-2a/PHASE_2A1_ENVIRONMENT_DIAGNOSTIC.md` | `ABS_WINDOWS` | 4, 10, 12, 40, 59, 60, 61, 62, 68, 69, 70, 71, 74, 91, 98, 99, 100, 107, 118, 121, 122, 129, 151, 152, 161, 172, 176, 180, 188, 199, 210, 216, 217, 220 | Internal environment diagnostic; contains local path references |
| `reports/multisource/phase-2a/PHASE_2A1_ENVIRONMENT_DIAGNOSTIC.md` | `USER_PROFILE_COMPONENT` | 10, 12, 59, 60, 61, 62, 68, 69, 70, 71, 74, 91, 118, 121, 122, 129, 151, 152, 161, 172, 176, 180, 188, 199, 210, 220 | Likely local-profile disclosure; values withheld; sanitize or exclude only by owner decision |
| `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md` | `ABS_WINDOWS` | 4, 18, 19, 20, 21 | Internal remediation report |
| `reports/multisource/RISK_REGISTER.md` | `ABS_WINDOWS` | 3, 43 | Internal risk report |
| `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md` | `ABS_WINDOWS` | 6, 147 | Internal source-availability report |
| `reports/multisource/STORAGE_ESTIMATES.md` | `ABS_WINDOWS` | 4 | Internal planning data |
| `reports/PHASE2_1_FINAL_REPORT.md` | `ABS_WINDOWS` | 29, 60, 72, 74 | Internal phase report |
| `reports/PHASE2_1_FINAL_REPORT.md` | `FILE_URI_WINDOWS` | 15, 16, 17, 19, 20, 32, 35, 36, 37, 38, 39, 68 | File-URI references; inspect before publication |
| `reports/PHASE2_2_FINAL_REPORT.md` | `ABS_WINDOWS` | 88, 90 | Internal phase report |
| `reports/PHASE2_2_FINAL_REPORT.md` | `FILE_URI_WINDOWS` | 11, 57, 64, 75, 126 | File-URI references; inspect before publication |
| `reports/PHASE2_FINAL_REPORT.md` | `ABS_WINDOWS` | 13, 132, 134 | Internal phase report |
| `reports/PHASE2_FINAL_REPORT.md` | `FILE_URI_WINDOWS` | 18, 32, 69, 80, 99, 115, 121, 169 | File-URI references; inspect before publication |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json` | `ABS_WINDOWS` | 5, 8 | Internal audit metadata |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md` | `ABS_WINDOWS` | 4, 20 | Internal audit report |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.json` | `ABS_WINDOWS` | 5 | Internal audit metadata |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.md` | `ABS_WINDOWS` | 4 | Internal audit report |
| `reports/PHASE5_VISUAL_QA_AUDIT.md` | `ABS_WINDOWS` | 25 | Internal audit report |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.md` | `FILE_URI_WINDOWS` | 21 | File-URI reference; inspect before publication |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.json` | `ABS_WINDOWS` | 4 | Internal audit metadata |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md` | `ABS_WINDOWS` | 3 | Internal audit report |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.json` | `ABS_WINDOWS` | 115 | Internal environment audit |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.md` | `ABS_WINDOWS` | 3, 34 | Internal environment audit |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.md` | `FILE_URI_WINDOWS` | 51 | File-URI reference; inspect before publication |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.md` | `USER_PROFILE_COMPONENT` | 34, 51 | Likely local-profile disclosure; values withheld |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.json` | `ABS_WINDOWS` | 9 | Internal Git audit |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.md` | `ABS_WINDOWS` | 3, 14 | Internal Git audit |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.json` | `ABS_WINDOWS` | 4 | Internal compatibility/security audit |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.md` | `ABS_WINDOWS` | 3 | Internal compatibility/security audit |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.json` | `ABS_WINDOWS` | 5 | Internal staging audit |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.md` | `ABS_WINDOWS` | 3, 17 | Internal staging audit |
| `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.md` | `ABS_WINDOWS` | 3 | Internal release-gate audit |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.json` | `ABS_WINDOWS` | 8 | Internal platform-validation audit |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md` | `ABS_WINDOWS` | 3, 28, 48 | Internal platform-validation audit |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md` | `USER_PROFILE_COMPONENT` | 48 | Likely local-profile disclosure; value withheld |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json` | `ABS_WINDOWS` | 4 | Internal scientific audit |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md` | `ABS_WINDOWS` | 3, 140, 210 | Internal scientific audit |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md` | `FILE_URI_WINDOWS` | 106, 107, 109 | File-URI references; inspect before publication |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md` | `USER_PROFILE_COMPONENT` | 106, 107, 109 | Likely local-profile disclosure; values withheld |
| `reports/pilot_integrity_audit.md` | `ABS_WINDOWS` | 17 | Internal pilot audit |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.json` | `ABS_WINDOWS` | 4 | Internal deployment audit |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.md` | `ABS_WINDOWS` | 4 | Internal deployment audit |
| `reports/VIETNAMIZATION_AUDIT.json` | `ABS_WINDOWS` | 5 | Internal audit metadata |
| `reports/VIETNAMIZATION_AUDIT.md` | `ABS_WINDOWS` | 4 | Internal audit report |
| `RESEARCH_PLAN.md` | `FILE_URI_WINDOWS` | 42, 55, 62 | File-URI references in internal planning |
| `tests/leakage/test_split_leakage.py` | `ABS_POSIX` | 85 | Likely test fixture; no user-profile component |

The exact path/token strings are intentionally omitted. A file being internally classified does not by itself prove the match is a leak; the table records the match and conservative context, not a legal or disclosure clearance.

## Closure and status

The seven Phase 2A.5 target files had no matches under this scan, but the complete archive has 201 location/category matches. Four internal reports contain user-profile components. The archive still includes internal audit/environment material and the 96 held/internal entries. Prior scans cannot be declared reconciled because their regex and scope configurations were not preserved.

Do not edit or remove any source, report, or archive in this phase. Required next step is an owner-authorized disclosure decision for each affected release candidate file, using a redacted review of the original lines; this report does not publish the matching values and does not approve any file for release.

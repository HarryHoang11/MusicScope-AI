# Phase 2A.6 — Expanded Disclosure and Privacy Review

## Scope and evidence

This review uses the existing Phase 2A.5 disclosure report, the Phase 2A.6 archive scan, and the current release archive. It does not open or print matched credential values or personal path values. No network scan or source modification was performed.

## Historical scan reconciliation

| Reported count | Evidence available | Result |
|---|---|---|
| 36 text-entry matches, including 3 user-profile-bearing paths | Referred to in `PHASE_2A1_RELEASE_DISPOSITION_REPORT.md`; original regex, file list, and exact match list are not preserved | UNRESOLVED — HISTORICAL SCAN NOT RECONCILABLE |
| 49 matches | Mentioned in prior audit context; no definition or result file is preserved | UNRESOLVED — HISTORICAL SCAN NOT RECONCILABLE |
| 55 matches | Mentioned in prior audit context; no definition or result file is preserved | UNRESOLVED — HISTORICAL SCAN NOT RECONCILABLE |

The three counts must not be compared as equivalent measurements. The 36, 49, and 55 totals differ in scope or pattern unless definitions are supplied. They cannot be reconciled to the later lexical scan without the original regexes, file lists, encoding rules, and exact locations.

## Seven-file scoped scan

`PHASE_2A5_DISCLOSURE_REVIEW.md` documents Local Absolute-Path Disclosure Scan v1.0 for these seven files:

- `notebooks/02_audio_feature_analysis.ipynb`
- `notebooks/03_statistical_analysis.ipynb`
- `notebooks/04_clustering_and_pca.ipynb`
- `notebooks/05_genre_classification.ipynb`
- `scripts/build_notebooks.py`
- `src/ingestion/licenses.py`
- `src/services/research_report_generator.py`

The v1.0 rule checks three scoped absolute-path forms and a narrow string-assignment pattern for API key, token, password, secret, and client secret names.

| Finding | Result | Limitation |
|---|---|---|
| Absolute local paths in seven files | Zero matches under v1.0 | Does not scan the whole repository or every path syntax |
| Credential-like assignments in seven files | Zero matches under the narrow rule | Not a general secret scanner |
| Historical seven-file flags | Not reproducible from the retained evidence | Prior regex and exact matches are missing |
| Seven-file result generalized to repository | Not supported | Scope is intentionally limited |

This result is `PARTIALLY VERIFIED` as a bounded technical scan. It is not proof that the repository or archive is free of secrets or disclosure issues.

## Expanded archive scan

Existing scan `PHASE_2A6_DISCLOSURE_SCAN.md` used Rule Set `MUSICScope-DisclosureScan-2.6.1`.

| Scope | Result |
|---|---|
| Archive entries | 273 total |
| Text-like entries | 246; 2,201,363 uncompressed bytes |
| Local Windows absolute-path matches | 129 location/category matches |
| Windows file-URI matches | 39 location/category matches |
| User-profile components | 32 location/category matches in 4 internal reports |
| POSIX absolute-path matches | 1 likely test fixture |
| Total redacted path/category locations | 201 unique location/category matches |
| Credential/token pattern matches | No matches under the documented lexical pattern categories |

The 201 value is a count of deduplicated path/line/category locations. It is not a count of confirmed privacy incidents. The scan can miss encoded, obfuscated, or dynamic path/credential forms.

## Sensitive-content handling

- No matched path value, profile name, credential, token, password, or secret value is reproduced here.
- Windows paths and file URIs are identified by relative archive path and line/category in the historical scan, not by matched value.
- The seven target files had no match under the current full archive scan.
- Four internal reports contain user-profile components; exact values remain withheld pending an owner-approved disclosure review.

## ZIP and release scope

The current ZIP SHA-256 is `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`. The archive contains:

- 19 HOLD entries,
- 77 INTERNAL_ONLY entries,
- internal environment and operational reports,
- local path/profile indicators,
- no lexical credential/token pattern match under the documented rule set.

Internal classification does not by itself prove a file is safe to publish after sanitization. The 77 internal entries remain excluded.

## Status

| Finding | Status |
|---|---|
| Seven-file local absolute-path scan | PARTIALLY VERIFIED |
| Seven-file credential-like assignment scan | PARTIALLY VERIFIED |
| Historical 36/49/55 reconciliation | UNRESOLVED — HISTORICAL SCAN NOT RECONCILABLE |
| Full archive path/profile scan | VERIFIED as the stated lexical result |
| Credential/token absence claim | PARTIALLY VERIFIED; only under the documented patterns |
| Release disclosure clearance | PENDING_OWNER_DECISION |

Evidence sources:

- `reports/multisource/phase-2a/phase-2a5/PHASE_2A5_DISCLOSURE_REVIEW.md`
- `reports/multisource/phase-2a/phase-2a6/PHASE_2A6_DISCLOSURE_SCAN.md`
- `reports/multisource/phase-2a/PHASE_2A1_RELEASE_DISPOSITION_REPORT.md`

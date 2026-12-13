# Phase 2A.4 — Release Guard Capability Assessment

## Scope

Read-only assessment of the current `scripts/package_release.py` and the proposed Phase 2A.3 guard design. The packaging script was not executed, including with `--help`; no code or test was changed. The current worktree already contains a user modification to that script, which was preserved.

The release archive has 273 entries, contains 19 held entries and 77 internal-only entries, and has no duplicate names. A prior CRC validation passed and the current archive hash is identical to that validated copy. These integrity facts do not compensate for unresolved content/rights blockers.

## Control-by-control assessment

| # | Required control | Current implementation evidence | Assessment |
|---:|---|---|---|
| 1 | Explicit, reviewed release allowlist | Script uses broad recursive inclusion with path/extension/token exclusions. | **ABSENT.** Exclusion heuristics are not approval evidence. |
| 2 | Block internal-only files | No content-bound internal disposition inventory is enforced. | **ABSENT.** Current ZIP contains 77 `EXCLUDE_INTERNAL` entries. |
| 3 | Block held entries | No manifest-classification gate binds `HOLD_LICENSE` / `HOLD_PROVENANCE` to candidate paths and hashes. | **ABSENT.** Current ZIP contains all 19 held entries. |
| 4 | Require verified data lineage | No requirement that dataset-derived artifacts have source snapshot, transform, generator, timestamp/version, and hash-bound provenance. | **ABSENT.** |
| 5 | Credential-like content scan with redaction | No content scan and redacted finding output were identified. | **ABSENT.** Filename/token exclusions are not a content scan. |
| 6 | Absolute local path scan | No text-content scan for drive, UNC, or Unix local paths was identified. | **ABSENT.** Multiple candidate archive members have path-like matches; values are withheld. |
| 7 | License and attribution evidence | No evidence-ID, per-file license, attribution, or required notice validation was identified. | **ABSENT.** |
| 8 | `.gitignore` consistency | No check that ignored local/generated files are absent from candidate packaging was identified. | **ABSENT.** |
| 9 | Duplicate path and case-collision rejection | No preflight normalized duplicate/case-fold collision check was identified. | **ABSENT.** Current archive has zero exact duplicate entry names, but that is not a preventive control. |
| 10 | Path traversal and unsafe link rejection | No archive-path normalization or symlink-escape gate was identified. | **ABSENT.** |
| 11 | Exact archive/manifest path, size, and per-file SHA match | Script does not enforce the Phase 2A.3 per-file manifest as an allowlist and hash gate. | **ABSENT.** |
| 12 | CRC and whole-archive checksum verification | Script performs post-build CRC and whole-ZIP SHA work. | **PARTIAL / POST-BUILD.** It verifies an artifact after it has already been written; it does not prevent unapproved content from being packaged. |
| 13 | `AUDIT_ONLY` and fail-closed `STRICT_RELEASE` modes | No mode that permits safe read-only audit while blocking packaging on unresolved severe findings was identified. | **ABSENT.** Current flow does not fail closed on unresolved rights/owner status. |

## Safe future design

Use an explicit, versioned candidate manifest with normalized relative path, file size, SHA-256, source lineage, license/attribution evidence IDs, classification, approval identity/date, and any required notices. Reject unknown classifications, duplicate/case-colliding paths, absolute paths, traversal, escaping links, ignored local files without explicit approval, unverified lineage, held/internal entries, missing rights evidence, and scan failures.

`AUDIT_ONLY` must be read-only and redact credential-like values and absolute path values from logs. It should report all findings and must never imply approval. `STRICT_RELEASE` must fail before archive creation if any blocking finding, owner decision, unknown license, required evidence, or scanner result remains unresolved. After an explicitly authorized build, compare the exact archive member set, size and per-file hashes to the approved manifest, validate CRCs, and verify the external checksum.

These are design recommendations only; Phase 2A.4 does not modify or implement a guard.

## Current assessment

The current archive-integrity checks are useful but post-build. The release guard is **not capable of enforcing the required content, provenance, rights, disclosure, or owner-decision controls**. Do not execute packaging or treat a checksum/CRC pass as release approval.

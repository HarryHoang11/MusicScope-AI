# PHASE 2A.3 — Automated Release Guard Design

## Scope

This is a proposed architecture only. No packaging script, test, workflow, archive or release artifact was modified or executed. The guard should be implemented and tested in a later, explicitly authorized change before relying on it for release.

## Inputs and output

The guard consumes:

1. A candidate file list/archive, normalized relative paths, content hashes and sizes.
2. An approved release manifest recording classification, lineage, license evidence, attribution evidence, approval ID and file SHA-256.
3. A versioned internal/HOLD policy list derived from the reviewed disposition.
4. Repository ignore rules, dependency/license evidence, and a secret-scanning ruleset.
5. A redaction policy for findings that may include local paths or credential-like content.

It emits a machine-readable result plus a human-readable summary. Each finding includes rule ID, severity, relative path, finding category, evidence reference, and closure condition. It must not include credential values or unnecessarily expose absolute local paths.

## Required checks

| Check | Proposed behavior | Strict-release blocking condition |
|---|---|---|
| Internal-only files | Match normalized candidate paths against the approved internal-only inventory and internal path classes (including reports, local probes and workflow state). | Any `EXCLUDE_INTERNAL` file is present. |
| Held files | Match paths and content hashes against `HOLD_LICENSE` / `HOLD_PROVENANCE` records. | Any held item is packaged, or its hash differs from the reviewed entry. |
| Data lineage | Require dataset-derived files to identify source snapshot/hash, transformation or generator, creation/version information, and linked license/attribution evidence. | Lineage is absent, unverified, or does not bind to the candidate hash. |
| Credential-like patterns | Scan eligible text files and archive names for recognized secret/key/token/password patterns. Redact matched values in output; scan binary files only with appropriate binary-safe detectors. | Any confirmed credential-like match, or scanner failure/unscanned required content. |
| Absolute local paths | Scan text content and archive paths for Windows drive paths, UNC paths and Unix home/root paths; report only relative file path and redacted match class. | Any local environment path is present unless reviewed and explicitly accepted. |
| License and attribution evidence | Require a valid license decision for each included content class, and required notice/citation files or references for every applicable dependency, dataset and asset. Validate evidence IDs and content hashes. | Missing, unknown, contradictory, or owner-pending license/attribution evidence. |
| `.gitignore` consistency | For each candidate path, compare package inclusion to `git check-ignore -v` / equivalent ignore evaluation. Report files ignored by Git but included by the package and tracked files omitted unexpectedly. | Any ignored local/generated file is included without an explicit, reviewed allow record. |
| Duplicate paths and traversal | Normalize separators and Unicode form; reject absolute paths, `..` segments, duplicate names, case-fold collisions, symlinks escaping the root, and archive names that normalize to the same target. | Any unsafe or ambiguous path. |
| Manifest/archive match | Compare the exact normalized path set and every member's size and SHA-256 with the approved manifest; additionally validate ZIP CRCs and reject unexpected entries. | Missing, extra, duplicate, size/hash/CRC-mismatched or unapproved archive entries. |

## Operating modes

### `AUDIT_ONLY`

- Read-only: never modifies candidate files, manifests, ZIPs or checksum files.
- Reports all findings with severity and evidence, including unresolved owner decisions.
- May return a nonzero audit status for policy violations, but must label it `AUDIT_ONLY` and never imply release approval.
- Redacts secret values and absolute path values in console, log and report output.
- Records the ruleset and input-manifest hashes so results can be reproduced.

### `STRICT_RELEASE`

- Fails closed. Packaging can proceed only when all blocking findings are closed and the candidate exactly matches the approved manifest.
- Rejects `EXCLUDE_INTERNAL`, `HOLD_LICENSE`, `HOLD_PROVENANCE`, unresolved `OWNER_DECISION_REQUIRED`, `UNKNOWN` lineage/license, missing approvals and scan failures.
- Requires successful post-build verification of the archive entry set, CRC, size and SHA-256 values and the external archive checksum.
- Produces no success-shaped fallback if a required scan or evidence source is unavailable.
- A human owner/legal decision is represented by a signed/reviewable evidence record, not by downgrading a finding or editing the scan output.

## Suggested execution sequence

1. Validate policy and evidence schemas; fail on unknown classification values or duplicate manifest paths.
2. Resolve and normalize candidate paths without following links outside the repository root.
3. Run path, internal/HOLD, ignore, secret, absolute-path, lineage and license/attribution checks.
4. In audit mode, emit findings only. In strict mode, stop before packaging if any blocker remains.
5. If authorized strict packaging is later implemented, compare the created archive against the approved manifest and validate all entries and CRCs.
6. Verify archive checksum independently; record final evidence without overwriting a protected artifact.

## Governance and limitations

- Keep policy data, owner approvals, evidence IDs and file hashes versioned and reviewable; a filename allow-list alone is insufficient.
- Separate dataset licensing from software licensing, model rights and UI-asset rights.
- Preserve `ALLOW_CANDIDATE` and `ALLOW_WITH_ATTRIBUTION` as provisional classifications until their evidence and approvals are complete; neither is an approval state.
- Do not infer redistributability from aggregation or from an internal eligibility classification.
- Scanner results require human review for false positives, license interpretation and rights-holder authorization. A guard reduces accidental inclusion; it cannot grant rights.
- Before adoption, implement tests for normalized path traversal/collisions, ignored files, redaction, missing/extra archive entries, hash/CRC mismatch, absent lineage, unresolved owner decisions and both modes' read-only/fail-closed behavior.

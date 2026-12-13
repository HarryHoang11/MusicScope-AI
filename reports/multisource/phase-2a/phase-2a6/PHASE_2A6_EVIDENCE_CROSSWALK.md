# Phase 2A.6 — Evidence Crosswalk

## Scope and method

This crosswalk maps the Phase 2A.5 unresolved/partial findings to current local evidence and next actions. Evidence is local-only; no external source or API was used. No protected files were modified. `VERIFIED` is limited to the fact stated in the row and does not mean legal approval.

## Phase 2A.5 blocker crosswalk

| Phase 2A.5 finding | Phase 2A.6 evidence / correction | Current status | Next required step |
|---|---|---|---|
| 19 archive entries are HOLD | All 19 are individually listed in the owner register with current SHA-256, unchanged class, gap code, conservative recommendation and owner status. | `OWNER_DECISION_REQUIRED` for all 19; release eligibility NO | Resolve rights/provenance evidence per H01-H19 and record authorized owner/rightsholder decision |
| 77 archive entries are INTERNAL_ONLY | All 77 are listed with current hashes, group, disclosure/evidence gap, proposed exclusion, owner status and release eligibility. | `OWNER_DECISION_REQUIRED` for all 77; release eligibility NO | Keep originals excluded unless owner authorizes a new sanitized-derivative review |
| No root software LICENSE and no software-license choice | Root `LICENSE` is absent; the existing neutral 2A.3 decision package remains the applicable comparison. README has no software-license grant. | `OWNER_DECISION_REQUIRED` | Owner selects scope/license and approves exact license text after dependency/asset review |
| 66 of 104 packages need review | All 66 local metadata versions match the locked versions. 65 have a matching license/notice-named file in `.dist-info`; Streamlit has none there. 53 of the 66 are lock-only with no parent edge recorded. | Local metadata facts `VERIFIED`; release clearance `UNRESOLVED`; Streamlit notice evidence `BLOCKED_BY_MISSING_EVIDENCE` | Reconcile filename-count differences, reconstruct exact package graph, review actual distribution notices and obtain qualified compatibility review |
| MagnaTagATune terms conflict and artist count is 230 vs 270 | Local registry, license matrix, manifest, and README still conflict. Local CSV hashes match the manifest; no authoritative local rights/count definition resolves the claims. | Conflict `VERIFIED` as local fact; actual rights/count `UNRESOLVED` | Obtain authoritative terms and a defined, reproducible artist-count population; keep HOLD |
| Seven disclosure targets and historical path totals differ | The seven target files match their archive copies and have no matches under scan 2.6.1. The full archive has 201 location/category matches; 32 user-profile-component matches across four reports. Earlier rules were not preserved. | Target scan `VERIFIED`; full archive matches `VERIFIED`; disclosure disposition `PARTIALLY_VERIFIED` | Owner-authorized line-level disclosure review; sanitize/exclude only under a new approved change; preserve redaction |
| Split audit has 25 cross-split hash groups | Prior report incorrectly searched only `data/splits/`. This review found the three split TSVs and checksum maps under `data/raw/metadata/data/`; their current size/hash values are recorded. The stored JSON still reports 25 groups/62 IDs overall and 25/60 in the genre subset. | Input availability `VERIFIED`; stored audit values `PARTIALLY_VERIFIED`; recomputation `BLOCKED_BY_MISSING_EVIDENCE` because project Python execution was denied by sandbox | Re-run the project implementation when the sandbox permits the interpreter; bind input hashes, reconcile the 84-row and genre-population gaps, review groups scientifically |
| Derived-output rights are not closed | MTG, FMA, and Magna source-level local evidence is summarized in the dataset rights report. It does not establish artifact-specific redistribution rights for charts, tables, notebooks, manifests or reports. | `UNRESOLVED` | Establish source-to-output lineage and authoritative terms; qualified rights review and owner decision |
| No fail-closed release gate is implemented | The prior Phase 2A.3 gate document is a design, not an implementation. Phase 2A.6 did not edit packaging code or tests. | `UNRESOLVED` / not implemented | Only under a separate approved scope, implement and test the gate; keep Phase 2B blocked meanwhile |

## Corrections and reconciliation notes

1. **Split input location:** `PHASE_2A5_SCIENTIFIC_INTEGRITY.md` said the split TSVs and checksum map were absent because it looked only under `data/splits/`. They are present under `data/raw/metadata/data/`. This corrects source-file availability, not the audit result. The audit was not executed again.
2. **Count meanings:** 55,609 is the available 50-distinct-artists-filtered clean-tags population. 55,701 is a local license-record count and a separate claimed raw-metadata count; only the license-record interpretation is supported by available local files. The cited full raw `raw_30s.tsv` is absent. 36,728, 36,664 and 36,367 refer to successive local filter/intersection stages; they are not rights counts. `36,664 - 36,367 = 297` rows lack genre tags; `36,728 - 36,664 = 64` eligible-classified license IDs lie outside the clean-tags catalog.
3. **Internal entry hash drift:** 95/96 current worktree hashes match the prior archive manifest. `.github/modernize/canvas-musicscope-phase-2a1.json` is the sole mismatch; the current worktree hash is recorded in the owner register and the previous manifest hash is retained there for comparison. No overwrite or correction was attempted.
4. **Python execution:** a single read-only audit invocation against the existing project virtual-environment interpreter returned `Access is denied` (exit 103), with the runtime indicating a likely sandbox restriction. No interpreter retry, permission change, package install, or alternate-runtime workaround was made. This prevents a fresh Python-backed reproduction in this session; it does not establish interpreter corruption.
5. **Archive baseline:** the ZIP remains 1,500,082 bytes with SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`. The checksum text continues to equal that ZIP hash. The checksum file was already a pre-existing Git modification at task start and was not changed by this work.

## Evidence register

| ID | Evidence / observation | Status | Limitation or required decision |
|---|---|---|---|
| EV01 | Branch `phase-8-accuracy-reliability`; HEAD `73f7ac27ff444595f909bdb3351f3645da25230a` | `VERIFIED` | Identity only |
| EV02 | ZIP size/hash and checksum text/hash observed before report creation | `VERIFIED` | ZIP/checksum were not modified |
| EV03 | Manifest count 273; 19 HOLD and 77 INTERNAL_ONLY entries | `VERIFIED` | Class labels do not establish eligibility |
| EV04 | 95/96 protected-entry hashes match the manifest; one internal file differs | `PARTIALLY_VERIFIED` | Owner to decide which internal record is authoritative |
| EV05 | MTG input hashes and reported stage definitions reviewed | `PARTIALLY_VERIFIED` | No fresh project-code recomputation; upstream source snapshot not authenticated |
| EV06 | Full raw 55,701 metadata population lacks its cited `raw_30s.tsv` snapshot | `UNRESOLVED` | Recover exact source snapshot and recount |
| EV07 | FMA local metadata files and recorded snapshot hashes observed | `PARTIALLY_VERIFIED` | Local hash does not establish upstream rights scope |
| EV08 | FMA metadata CC BY 4.0 scope is not established by available local terms | `UNRESOLVED` | Authoritative license scope and attribution evidence required |
| EV09 | Magna local rights/count claims conflict | `VERIFIED` | Conflict is verified; true rights/count remain unresolved |
| EV10 | 66 review-package metadata versions match the lock; local notice-name evidence exists for 65 | `VERIFIED` as local metadata/file facts | No package release clearance |
| EV11 | Package parentage, completeness of notices, and license compatibility for the actual release | `UNRESOLVED` | Build/SBOM mapping and qualified review required |
| EV12 | Streamlit local frontend bundle assets inventoried; no license/notice-named file in installed package tree | `PARTIALLY_VERIFIED` | Installed environment is not the final release artifact |
| EV13 | Root software `LICENSE` absent; no README software-license grant found | `VERIFIED` | Owner must select or decline a public software license |
| EV14 | Versioned full-archive scan: 246 text-like entries, 201 path/category locations | `VERIFIED` | Lexical detector is not exhaustive; context review required |
| EV15 | User-profile components match in four internal reports; values withheld | `PARTIALLY_VERIFIED` | Owner must decide disclosure disposition |
| EV16 | No credential-assignment or token-shape matches under scan 2.6.1 patterns | `PARTIALLY_VERIFIED` | Not proof of absence of all secrets/encodings |
| EV17 | Three split TSVs and checksum maps found locally; current size/hashes recorded | `VERIFIED` | Availability does not validate previous result |
| EV18 | Stored audit JSON records 25/62 overall and 25/60 genre hash findings | `PARTIALLY_VERIFIED` | Stored result not recomputed; genre generation and count mismatch unresolved |
| EV19 | Project Python execution attempt was denied by sandbox (exit 103) | `BLOCKED_BY_MISSING_EVIDENCE` | Needs sandbox policy permitting the project interpreter path |
| EV20 | Actual use of these split inputs in any model run | `UNRESOLVED` | Local report says no model trained/evaluated; external/unrecorded use is not excluded |
| EV21 | Owner dispositions for 19 HOLD and 77 INTERNAL_ONLY items | `OWNER_DECISION_REQUIRED` | No authorized choices supplied; all 96 remain ineligible |
| EV22 | Fail-closed release gate | `UNRESOLVED` | Design exists; implementation/testing is outside this evidence-closure phase |

Counts are by evidence-register row: **8 `VERIFIED`, 7 `PARTIALLY_VERIFIED`, 5 `UNRESOLVED`, 1 `OWNER_DECISION_REQUIRED`, and 1 `BLOCKED_BY_MISSING_EVIDENCE`**. The owner register separately contains **96 pending file-level decisions**. These counts do not imply release readiness.

## Overall disposition

There are no legal approvals, no owner approvals, and no Phase 2B authorization. All 19 held entries and 77 internal-only entries remain excluded from release eligibility. No source, test, dataset, output, archive, checksum, package, or branch was changed for this crosswalk.

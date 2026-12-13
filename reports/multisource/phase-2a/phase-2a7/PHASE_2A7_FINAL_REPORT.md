# Phase 2A.7 - Final Report

## Final status

**MTG-DEPENDENT**

No implementation or test pass proves independence. The repository remains partially decoupled, but active MTG assumptions remain in runtime status, legacy training/evaluation, provenance labels and dashboard defaults.

## Active MTG dependencies

Twelve distinct active component areas were identified:

1. Dataset registry and primary role.
2. Platform status and pilot gate.
3. MTG adapter.
4. Real feature source service.
5. Legacy multilabel training guard.
6. Real-origin label in the legacy suite.
7. Page 09 model evaluation.
8. Page 08 classification.
9. Page 03 audio feature requirements.
10. Overview/app and MTG-specific dashboard copy.
11. Research/report generators.
12. MTG license/channel/data-builder logic.

Historical references, reports and archived charts are not counted as active dependencies.

## Best alternative

**GTZAN** is the best immediate technical alternative.

Evidence:

- 1,000 real WAV candidates exist locally.
- 999 validate; one known corrupt file is isolated.
- 10 genre labels are locally available.
- GTZAN adapter, manifest, cache and e2e test exist.
- Local feature cache and benchmark integration support exist.

Rights remain unresolved for redistribution. GTZAN is appropriate only for internal academic technical use unless separate licensing/owner clearance is obtained.

## Migration feasibility

Yes, technically for a local demo if the existing adapter/cache is used and legacy MTG checks are replaced with explicit dataset verification. Redistribution or a public release is not authorized.

## Code changes

No source or test code was changed.

## Tests

No tests passed.

- VS Code discovery: no matching test items.
- Direct focused pytest: executable failure with exit `3221225781`.

## Out-of-scope mutations

No PR5/worktree/Terra AI/ZIP/checksum/source/test/data changes were made.

## Exit criteria

No criterion establishing `MTG-INDEPENDENT-VERIFIED` was met:

- Active MTG dependencies remain.
- GTZAN has real audio but rights are unclear for redistribution.
- Pipeline is partially multi-dataset, but legacy training is blocked by MTG status.
- Tests did not execute.
- Dashboard still has MTG assumptions.

## Remaining blockers

- Decouple legacy real-audio guard and origin labels.
- Make real feature loading dataset-selectable.
- Add GTZAN missing-MTG tests and provenance assertions.
- Clarify GTZAN usage rights.
- Re-run focused tests in an executable environment.

**Phase 2B remains not started. The project does not achieve MTG independence in this phase.**

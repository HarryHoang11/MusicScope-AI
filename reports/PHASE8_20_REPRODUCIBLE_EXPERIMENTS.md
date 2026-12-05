# Phase 8.20 — Reproducible ML Experiments

## Scope
- Define a stable experiment manifest with dataset/config SHA-256, official split ID, random seed, package versions, and optional Git revision.
- Canonicalize configuration serialization so dictionary key ordering does not alter its fingerprint.
- Verify each manifest integrity hash before comparison, then report exactly which reproducibility conditions differ.
- Extend `configs/model_config.yaml` with an explicit seed policy and required provenance fields.

## Safety and evidence boundaries
This phase does not train a model, fetch data, or generate metrics. A manifest is only a record of declared inputs; it does not independently prove dataset licensing, audio validity, or model correctness. Phase 8.19 remains the authority for production-evaluation eligibility.

## Current status
Real audio remains blocked and no trained model is verified. Therefore this framework can validate synthetic engineering fixtures and configuration reproducibility only; it cannot establish real-world model performance.

## Validation
Eleven test cases cover stable fingerprints, key-order invariance, invalid provenance, dataset/config drift, and library-version drift. CI on Linux and Windows is required before acceptance.

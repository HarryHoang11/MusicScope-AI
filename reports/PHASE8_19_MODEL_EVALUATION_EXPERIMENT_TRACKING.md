# Phase 8.19 — Model Evaluation & Experiment Tracking

## Scope
- Add a provenance-aware experiment record for existing multi-label classification results.
- Validate metric names, numeric values, finite values, and [0, 1] bounds.
- Compare candidate and baseline metrics using candidate-minus-baseline deltas.
- Show evaluation provenance and readiness status directly on the Model Evaluation page.
- Retain the dataset SHA-256 fingerprint in the experiment record when one is supplied.
- Gate final evaluation eligibility on real verified audio, a dataset SHA-256 fingerprint, a verified model artifact, and the independent test split.

## Metric contract
Supported classification metrics: Micro/Macro Precision, Recall and F1, Weighted F1, Hamming Loss, and Subset Accuracy. MAE/RMSE are rejected because the current target is multi-label classification, not regression.

## Evidence policy
- Synthetic previews are always labelled `SYNTHETIC_OR_UNVERIFIED`.
- Validation results cannot be marked as final production evaluation.
- A real test record is eligible only when audio, dataset fingerprint, and model artifact are verified.
- This phase records supplied results; it does not train a model or create performance claims.

## Current project status
The MTG-Jamendo real-audio pipeline remains blocked and no trained model is verified. Therefore current synthetic preview results remain engineering-only and cannot satisfy the production evaluation gate.

## Validation
Twelve test cases cover provenance gates, synthetic-result handling, metric bounds, rejected regression metrics, fingerprint/split validation, and baseline deltas. Cross-platform CI is the acceptance gate.

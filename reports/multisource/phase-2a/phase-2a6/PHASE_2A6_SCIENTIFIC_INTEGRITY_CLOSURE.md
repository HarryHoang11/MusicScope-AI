# Phase 2A.6 — Scientific Integrity Closure

## Scope and method

Read the stored split audit, its local implementation, source split/checksum files, the Phase 2A.5 scientific review, and the local model-evaluation report. No split, model, or dataset was changed; no training or evaluation was run.

## Split and checksum evidence

The Phase 2A.5 review searched only `data/splits/` and incorrectly described the split TSVs and checksum map as absent. This Phase 2A.6 review found the source inputs under `data/raw/metadata/data/`. The correction is important: the files are locally present, but project-code recomputation was not performed because the attempt to launch the project `.venv` Python interpreter was denied by the sandbox (exit 103, `Access is denied`). No alternate runtime or permission workaround was attempted.

| Local input | Size | SHA-256 |
|---|---:|---|
| `data/raw/metadata/data/splits/split-0/autotagging-train.tsv` | 4,461,782 | `3b6766ee0a0aea01fa2c2c34769cb3873c0adc04378bba35912edad37077f42b` |
| `data/raw/metadata/data/splits/split-0/autotagging-validation.tsv` | 1,680,437 | `b93639bc4f716148e7a41e35e9a1d73058a0b9e65c1cc723b66e9e72726072a7` |
| `data/raw/metadata/data/splits/split-0/autotagging-test.tsv` | 1,611,903 | `c80e43416e89afc0b2656849e8d4d6f076ca0426003d7e0148ac8cdc6254d366` |
| `data/raw/metadata/data/download/raw_30s_audio_sha256_tracks.txt` | 4,425,393 | `afa8a6d86ad2d6982f71a65525aee75f87387bc7937684b98da960c429d87b6a` |
| `data/raw/metadata/data/download/autotagging_moodtheme_audio_sha256_tracks.txt` | 1,472,177 | `c978880b055fd38e66a87c4de8cb0e473c96b262f5963d1c28db2912b78cd738` |
| `data/splits/split_audit.json` | 16,757 | `b39a635146dcc88a41471af22a14222581fe531e7c859d099b973d62040403ad` |

`src/validation/splits.py` implements two distinct checks. `audit_split_partitions` checks malformed rows, duplicate track IDs, and artist/track ID overlaps. `audit_cross_split_checksums` separately maps track IDs to supplied SHA-256 values and counts equal hashes spanning partitions. The stored JSON says `PASS` for the ID/artist/schema checks; that status does not mean the audio-hash audit is clean.

The stored audit records:

- Overall partitions: train 32,859; validation 11,101; test 11,565; total 55,525. This is 84 below the 55,609 clean-tags rows.
- Genre-subset partitions: 32,572 + 11,043 + 11,479 = 55,094.
- Overall audio checksum map: 55,701 checked hashes; 25 cross-split duplicate-hash groups; 62 affected track IDs; 440 within-split duplicate-hash groups.
- Genre-subset audit: 25 cross-split groups affecting 60 IDs.
- Zero recorded cross-partition track-ID or artist-ID overlaps.

These are verified as values stored in the hashed audit JSON, not reproduced results. The 55,701 checked-hash count is not evidence that all 55,701 IDs occur in the split files. The split TSVs and source hash map now exist locally, but the audit JSON does not bind itself to their hashes or to a generator revision. No local generator for the `genre_subset` result was found; the split implementation only reads a supplied mapping and the audit result. Accordingly, the 84-record partition difference and the 55,094 genre population remain unreconciled.

The stored JSON retains detailed occurrence data for only the first ten cross-split groups. Examples include:

| SHA-256 | Recorded occurrences |
|---|---|
| `eef11556fbcdcfa491dbcce2fd8afcd072dc860ddfe644e7c490b5f193586019` | train `track_0017146`; test `track_0024836` |
| `175fea7e7d79614fafc54a00140549a29649f3b848289e4a5d0e3865e17584c8` | train `track_0017148`; test `track_0024835` |
| `3495eae116d624fe30bc112c5d2acdbf04193575eabfe1988a0a345c4b6a8871` | train `track_0017155`; test `track_0024837` |
| `454f21d00532a2384ed9224de485c628b1659e464610b4bba1d17a4a518a6786` | train `track_0017157`; test `track_0017178` |
| `ec721bfaa302d10d76277aa637b8ab6118e6f3e6ccfbe6edd70d820cbdf75df8` | train `track_0897105`; validation `track_0897135` |
| `b403413c21466124ef04be42c360ad560f80ccc21b4646f80fbe3ec88e837df5` | two train IDs and validation `track_1148781` |
| `04b23f5a99d84db4c4047e3174f34aeb28a7c5083992294b8a0170265591ddee` | two train IDs and validation `track_1148782` |
| `60c68034cf1267c1e6300d2d5ea04238453e5ad3cefc1af40d332b8e2d4d3159` | two train IDs and validation `track_1148776` |
| `8aab76690521a68272ab0196801f2b174ecba1e1b7f3ccda11b12d842392586a` | two train IDs and validation `track_1148777` |
| `d25f446f75bce4e9bec482f19cdba4fc5e7e4a6c0bf7561ca375e8fc455146e2` | train `track_1136881`; validation `track_1148774` |

For groups with three occurrences, the full train IDs are preserved in `data/splits/split_audit.json`; the table above abbreviates only those occurrence lists, not the underlying audit. A matching SHA-256 establishes equal byte sequences only if the hash map and source identity are correct. It is not the same as a duplicate track ID, and it does not establish that the tracks are the same recording or that model leakage occurred.

## Training/evaluation-use assessment

No model files were found under `models/trained`. `outputs/reports/model_evaluation_report.md` explicitly states that no model has been trained and no evaluation result exists because the audio experiment is blocked. This supports that no local trained model artifact/use was evidenced in this review. It does not prove that no training was performed elsewhere or by an unrecorded process. Therefore:

- **Observed:** checksum groups exist in the stored audit; there is a plausible leakage risk if the exact split/hash inputs were used in evaluation.
- **Not established:** whether the split was actually used to train or evaluate a model.
- **Not claimed:** that model leakage occurred.

Required closure is a permitted rerun of the project audit against the exact hashed inputs, a reproducible explanation of the genre-subset filter and the 84-record difference, disposition of each cross-split hash group by a scientific reviewer, and provenance showing whether these splits were used in any run. Do not repair or regenerate splits as part of this evidence phase.

## License chart classification

The stored `verified_license_distribution.csv` has 55,701 rows classified as:

| Category | Records |
|---|---:|
| CC BY-NC-SA | 21,399 |
| CC BY-NC-ND | 15,584 |
| CC BY-SA | 9,933 |
| CC BY-ND | 3,303 |
| CC BY | 3,122 |
| CC BY-NC | 2,274 |
| Other | 86 |
| **Total** | **55,701** |

The local parser groups CC BY, CC BY-SA, CC BY-NC and CC BY-NC-SA into `APPROVED_NONCOMMERCIAL_RESEARCH`, while excluding ND variants and `Other` from the pilot filter. This is a project rule, not a grant. The chart legend calls green categories “valid non-commercial research,” which inaccurately implies NC applies to CC BY and CC BY-SA and collapses SA versus non-SA conditions. CC BY-NC-ND and CC BY-ND likewise differ on NC. Attribution, NC, SA and ND must remain distinct; no chart or table was edited.

## Evidence status

| Finding | Status | Required closure |
|---|---|---|
| Source split and hash-map files exist; sizes and hashes recorded | `VERIFIED` as local file facts | Bind them to a regenerated audit result |
| Stored 25/62 and genre 25/60 duplicate-hash counts | `VERIFIED` as audit JSON contents; reproduction not established | Rerun through project code when the sandbox permits the project interpreter |
| 84-record difference and genre-subset generator/filter | `UNRESOLVED` | Recover generator/filter and reconcile the populations |
| Actual model training/evaluation use | `UNRESOLVED` | Run-level provenance or equivalent owner-approved evidence |
| Model leakage | Not asserted | Scientific reviewer to assess only after reproducible audit and use evidence |
| License chart interpretation | `PARTIALLY_VERIFIED` | Correct or substantiate separately under an authorized task; chart remains on HOLD |

No split, report, chart, table, or dataset was modified. Phase 2B remains blocked.

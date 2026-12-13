# Phase 2A.5 — Disclosure Review

## Scope and scan rule

Read-only review of these seven previously flagged files only:

- `notebooks/02_audio_feature_analysis.ipynb`
- `notebooks/03_statistical_analysis.ipynb`
- `notebooks/04_clustering_and_pca.ipynb`
- `notebooks/05_genre_classification.ipynb`
- `scripts/build_notebooks.py`
- `src/ingestion/licenses.py`
- `src/services/research_report_generator.py`

The scan is named **Local Absolute-Path Disclosure Scan v1.0**. It checks each notebook cell’s source lines and each Python source line for:

1. Drive-rooted Windows paths: `(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\r\n"'<>]*`
2. UNC paths: `(?<![A-Za-z0-9])\\\\[^\\/\s]+\\[^\\/\s]+(?:\\[^\s"'<>]*)?`
3. Selected rooted POSIX paths: `(?<![\w:])/(?:home|Users|mnt|tmp|workspace|workspaces|var)/[^\s"'<>]+`

Before path matching, URL-scheme tokens beginning `http://` or `https://` are removed from the candidate line to avoid treating URL slashes as local roots. It does not attempt to detect every possible filesystem convention, environment variable, encoded path, or path assembled dynamically. A second narrow credential-like assignment scan recognizes string assignments to names containing `api_key`, `token`, `password`, `secret` or `client_secret`; it is not a general secret scanner. Candidate values are never written to output.

## Findings

| Finding | File scope | Exact location | Observation | Interpretation | Confidence | Missing evidence / owner decision |
|---|---|---|---|---|---|---|
| DISC-01 | All seven files | No file/cell/line match | Zero matches for the three scoped absolute-path patterns after URL exclusion | No matching absolute local path was found under v1.0; this is not proof that all disclosures are absent | PARTIALLY VERIFIED; high confidence within stated regex scope | Prior Phase 2A.4 flags did not preserve their regex or exact cell/line matches, so those seven earlier flags cannot be reconciled. Owner should decide whether the bounded scan is sufficient or require a broader approved scan. |
| DISC-02 | All seven files | No file/cell/line match | Zero matches for the narrow credential-like assignment rule | No candidate under the stated name/assignment pattern; not a comprehensive secret scan | PARTIALLY VERIFIED; high confidence within stated regex scope | Broader secret scanning would need explicit scope and safe output handling; do not publish candidate values. |
| DISC-03 | `src/ingestion/licenses.py`; `src/services/research_report_generator.py`; `scripts/build_notebooks.py` | Prior broad scan locations: `licenses.py:14`; `research_report_generator.py:461–464`; `build_notebooks.py:234, 236, 252, 254`; `research_report_generator.py:434`. No corresponding match under v1.0 | The first two locations were reported as URL-scheme matches; the remaining locations were broad path-like hits not reproducible under the boundary-aware absolute-path rule. Exact literals are omitted. | No current hit was classified as a local absolute path. Relative/project references and URL examples are not local absolute paths. The old matches cannot safely be classified as placeholders, documentation examples, or local-environment paths without their original rule/context. | PARTIALLY VERIFIED | Prior scan did not retain its versioned rule or exact captured snippets; no owner decision is recorded on whether relative paths and URLs need a separate disclosure policy. |
| DISC-04 | All seven files | File identity | Current file hashes match the archive copies for the seven files | The inspection applies to the same bytes reviewed in the current archive baseline | VERIFIED for identity only | Does not establish broader privacy or release clearance. |

Hashes for the inspected files:

| File | SHA-256 |
|---|---|
| `notebooks/02_audio_feature_analysis.ipynb` | `d547a10931e06ea1ab2a122e85e272f6dcd7e7673e00972502c9637c4fe5a30a` |
| `notebooks/03_statistical_analysis.ipynb` | `7bf536abe516eeb19c13c00de641e6e8a033f9db373abe2183007df362d6fbf7` |
| `notebooks/04_clustering_and_pca.ipynb` | `ba1a81d2bdf63a2349dd43d271d8527664464a922ad5c35e5af63177153f0916` |
| `notebooks/05_genre_classification.ipynb` | `1bb563272107f0725086da84ba24e1b7599b6f4c8e7eae4472ec7694e5c4c4b5` |
| `scripts/build_notebooks.py` | `39cf378c1aa59c90bd7d5fdce7f337b2dab0ec246dceba58038349e0d7ffebbf` |
| `src/ingestion/licenses.py` | `30989013061379b1d6eb62be9d7f2b01156ead51eea4ab48ac612e86089fa694` |
| `src/services/research_report_generator.py` | `fc809102927ec224545267ed4499c525c1aff008d63cbef96c222269b70fe5e7` |

No absolute path or credential-like value is reproduced in this report. This scan does not alter source files, notebooks or archive contents. The earlier seven-file flags remain unresolved as historical findings because the earlier matcher and exact locations are unavailable; v1.0 is a fresh, narrower result, not a retroactive proof that the old flags were false.

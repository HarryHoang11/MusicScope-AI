"""Unit tests for release packaging exclusions, dataset isolation, and .gitignore scoping."""

from __future__ import annotations

import zipfile
from pathlib import Path

from scripts.package_release import build_release_zip, collect_release_files, should_include


def _touch(path: Path, content: bytes = b"ok") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def test_release_collection_excludes_prohibited_assets_and_preserves_project_files(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    outside_root = tmp_path / "outside"
    repo_root.mkdir()
    outside_root.mkdir()

    # Legitimate project files that MUST be included (including similar names outside forbidden dirs)
    allowed_paths = [
        _touch(repo_root / "app.py", b"print('ok')"),
        _touch(repo_root / "README.md", b"# MusicScope AI"),
        _touch(repo_root / "pyproject.toml", b"[project]\nname='musicscope-ai'"),
        _touch(repo_root / "LICENSE", b"MIT"),
        _touch(repo_root / "src" / "services" / "backup_dataset_service.py", b"# service"),
        _touch(repo_root / "src" / "data" / "adapters" / "gtzan_adapter.py", b"# adapter"),
        _touch(repo_root / "dashboard" / "components" / "backup_datasets.py", b"# ui"),
        _touch(repo_root / "docs" / "MODEL_CARD.md", b"# card"),
        _touch(repo_root / "docs" / "openmic_review_notes.md", b"# doc note"),
        _touch(repo_root / "tests" / "unit" / "test_backup_helpers.py", b"# test"),
        _touch(repo_root / "configs" / "project_config.yaml", b"seed: 42"),
        _touch(repo_root / "DATASET_CARD.md", b"# Dataset Card"),
        _touch(repo_root / "PROJECT_SPEC.md", b"# Spec"),
        _touch(repo_root / "reports" / "license_audit.md", b"# Audit"),
        _touch(repo_root / "reports" / "multisource" / "LICENSE_MATRIX.md", b"# Matrix"),
        _touch(repo_root / "outputs" / "tables" / "verified_license_distribution.csv", b"license,count\ncc,10"),
        _touch(repo_root / "outputs" / "charts" / "04_license_distribution.png", b"PNG"),
        _touch(repo_root / "outputs" / "exports" / "research_provenance.json", b"{}"),
        _touch(repo_root / "src" / "ingestion" / "licenses.py", b"# license policy"),
        _touch(repo_root / "data" / "splits" / "split_audit.json", b"{}"),
        _touch(repo_root / "data" / "manifests" / "mtg_jamendo_manifest.json", b"{}"),
        _touch(repo_root / "data" / "manifests" / "fma_small_manifest.json", b"{}"),
        _touch(repo_root / "data" / "manifests" / "magnatagatune_manifest.json", b"{}"),
        _touch(repo_root / "data" / "manifests" / "audio_channel_probe.json", b"{}"),
        # Benign paths whose filenames contain substring "msd" inside normal words (W-C2)
        _touch(repo_root / "data" / "custom" / "itemsdata.csv", b"id,val\n1,2"),
        _touch(repo_root / "assets" / "termsdoc.md", b"# Terms doc"),
        _touch(repo_root / "data" / "metrics" / "rmsdiff_report.json", b"{}"),
        _touch(repo_root / "assets" / "paramsdict.json", b"{}"),
    ]

    # Forbidden dataset binaries, archives, nested caches, backup dirs, model artifacts, and restricted datasets
    forbidden_paths = [
        _touch(repo_root / "data" / "backup" / "fma" / "metadata" / "features.csv", b"f1,f2"),
        _touch(repo_root / "data" / "backup" / "gtzan" / "genres" / "jazz" / "jazz.00001.wav", b"RIFF"),
        _touch(repo_root / "data" / "backup" / "gtzan" / "genres.tar.gz", b"gzdata"),
        _touch(repo_root / "data" / "backup" / "magnatagatune" / "mp3.zip.001", b"part1"),
        _touch(repo_root / "data" / "processed" / "cache" / "gtzan" / "features.parquet", b"PAR1"),
        _touch(repo_root / "data" / "processed" / "cache" / "gtzan" / "mel_spectrograms.npz", b"PK"),
        _touch(repo_root / "data" / "processed" / "cache" / "fma" / "shard_0001.npz", b"PK"),
        _touch(repo_root / "data" / "processed" / "cache" / "deam" / "extraction_status.json", b"{}"),
        _touch(repo_root / "models" / "experiments" / "gtzan" / "model_bundle.joblib", b"joblib"),
        _touch(repo_root / "models" / "experiments" / "gtzan" / "evaluation_report.json", b"{}"),
        _touch(repo_root / "data" / "openmic_2018" / "metadata.csv", b"openmic"),
        _touch(repo_root / "data" / "manifests" / "openmic_manifest.json", b"{}"),
        _touch(repo_root / "data" / "msd" / "msd_summary_file.h5", b"HDF"),
        _touch(repo_root / "data" / "manifests" / "msd_audit.json", b"{}"),
        _touch(repo_root / "data" / "gtzan" / "track_note.txt", b"research-only"),
        # W-C1: excluded gitignored raw/CSV dumps & GTZAN manifest with local paths
        _touch(repo_root / "data" / "manifests" / "audio_licenses.csv", b"track_id,license\n1,cc"),
        _touch(repo_root / "data" / "manifests" / "exclusions.csv", b"track_id,reason\n1,dup"),
        _touch(repo_root / "data" / "manifests" / "pilot_missing.csv", b"track_id\n1"),
        _touch(repo_root / "data" / "manifests" / "pilot_candidates_proposed.csv", b"track_id\n1"),
        _touch(repo_root / "data" / "manifests" / "pilot_actual.csv", b"track_id\n1"),
        _touch(repo_root / "data" / "manifests" / "gtzan_manifest.json", b"{}"),
        _touch(repo_root / "data" / "raw" / "metadata" / "audio_licenses.txt", b"raw license dump"),
        _touch(repo_root / "data" / "raw" / "metadata" / "download_manifest.json", b"{}"),
        _touch(repo_root / "data" / "raw" / ".gitkeep", b""),
        # W-C2: actual dataset-token paths MUST remain blocked
        _touch(repo_root / "data" / "msd2011" / "meta.csv", b"msd"),
        _touch(repo_root / "data" / "openmic2018" / "labels.csv", b"openmic"),
        _touch(repo_root / "data" / "gtzan_v1" / "note.txt", b"gtzan"),
        _touch(repo_root / "models" / "echonest_weights" / "w.json", b"{}"),
        _touch(repo_root / "assets" / "msd_subset" / "tracks.csv", b"msd"),
        _touch(repo_root / "data" / "random_archive.zip", b"PK"),
        _touch(repo_root / "data" / "fsd50k" / "eval_audio.z01", b"part"),
        _touch(repo_root / "outputs" / "backup_dump.parquet", b"PAR1"),
        _touch(repo_root / "src" / "accidental_dump.npz", b"PK"),
        _touch(repo_root / ".streamlit" / "secrets.toml", b"token='abc'"),
        _touch(repo_root / "data" / "backup" / "gtzan" / "._blues", b"appledouble"),
        _touch(repo_root / "Models" / "Experiments" / "OpenMIC" / "eval.JSON", b"{}"),
    ]

    # File outside intended repository root must be rejected
    outside_file = _touch(outside_root / "outside_secret.txt", b"secret")
    assert should_include(outside_file, root=repo_root) is False

    collected = collect_release_files(root=repo_root)
    collected_rel = {p.resolve().relative_to(repo_root.resolve()).as_posix() for p in collected}

    for p in allowed_paths:
        rel = p.relative_to(repo_root).as_posix()
        assert rel in collected_rel, f"Legitimate project file unexpectedly excluded: {rel}"

    for p in forbidden_paths:
        rel = p.relative_to(repo_root).as_posix()
        assert rel not in collected_rel, f"Forbidden artifact unexpectedly included: {rel}"

    # Verify dry-run and real archive construction inside isolated tmp_path never exceed repo root
    dry = build_release_zip(root=repo_root, dist_dir=tmp_path / "dist", dry_run=True)
    assert dry["dry_run"] is True
    assert set(dry["included_files"]) == collected_rel

    pkg = build_release_zip(root=repo_root, dist_dir=tmp_path / "dist", dry_run=False)
    zip_path = Path(str(pkg["zip_path"]))
    assert zip_path.is_file()
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert names == collected_rel
        assert all(not n.startswith("..") and not n.startswith("/") for n in names)

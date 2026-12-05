"""Unit tests for Pilot manifest selection and governance gates."""

import csv
from pathlib import Path

import pytest

from src.ingestion.pilot import select_pilot_candidates_from_bucket


def test_pilot_selector_enforces_license_checksum_and_audio_presence(tmp_path: Path) -> None:
    splits_dir = tmp_path / "splits"
    splits_dir.mkdir()
    split_files = {}
    rows_by_split = {
        "train": [
            "track_0000110\tartist_000001\talbum_000001\t10/110.mp3\t120.0\tgenre---rock",
            "track_0000210\tartist_000001\talbum_000001\t10/210.mp3\t120.0\tgenre---rock",
        ],
        "validation": [
            "track_0000310\tartist_000002\talbum_000002\t10/310.mp3\t120.0\tgenre---pop",
        ],
        "test": [
            "track_0000410\tartist_000003\talbum_000003\t10/410.mp3\t120.0\tgenre---jazz",
        ],
    }
    for name, rows in rows_by_split.items():
        p = splits_dir / f"{name}.tsv"
        p.write_text("\n".join(["TRACK_ID\tARTIST_ID\tALBUM_ID\tPATH\tDURATION\tTAGS", *rows]), encoding="utf-8")
        split_files[name] = p

    lic_csv = tmp_path / "licenses.csv"
    with lic_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["track_id", "license_category", "license_url", "eligibility_decision"],
        )
        w.writeheader()
        w.writerow({"track_id": "track_0000110", "license_category": "CC BY", "license_url": "u1", "eligibility_decision": "ELIGIBLE"})
        w.writerow({"track_id": "track_0000210", "license_category": "CC BY-NC-ND", "license_url": "u2", "eligibility_decision": "EXCLUDED"})
        w.writerow({"track_id": "track_0000310", "license_category": "CC BY-SA", "license_url": "u3", "eligibility_decision": "ELIGIBLE"})
        w.writerow({"track_id": "track_0000410", "license_category": "CC BY-NC", "license_url": "u4", "eligibility_decision": "ELIGIBLE"})

    sha_map = {
        "track_0000110": "sha1",
        "track_0000210": "sha2",
        "track_0000310": "sha3",
        "track_0000410": "sha4",
    }

    audio_root = tmp_path / "audio"
    (audio_root / "10").mkdir(parents=True)
    (audio_root / "10/110.mp3").write_bytes(b"fake")
    (audio_root / "10/310.mp3").write_bytes(b"fake")
    # 10/410.mp3 intentionally absent locally

    selected, summary = select_pilot_candidates_from_bucket(
        split_files, lic_csv, sha_map, cross_split_excluded_ids=set(), bucket="10", audio_root=audio_root
    )
    assert summary["selected_count"] == 2
    assert {r["track_id"] for r in selected} == {"track_0000110", "track_0000310"}
    assert summary["excluded_within_bucket"]["license_not_eligible"] == 1
    assert summary["excluded_within_bucket"]["audio_file_missing_locally"] == 1


def test_real_pilot_candidates_proposed_has_no_nd_and_all_splits() -> None:
    p = Path("data/manifests/pilot_candidates_proposed.csv")
    if not p.is_file():
        pytest.skip("Optional verified MTG-Jamendo pilot manifest is not present in this clean checkout")
    with p.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert 300 <= len(rows) <= 500
    assert {r["split_name"] for r in rows} == {"train", "validation", "test"}
    assert all("ND" not in r["license_category"] for r in rows)
    assert all(r["audio_available_locally"] == "False" for r in rows)

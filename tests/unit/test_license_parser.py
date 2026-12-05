"""Unit tests for MTG-Jamendo per-track license parsing and ND exclusion rules."""

import csv
from pathlib import Path

import pytest

from src.ingestion.licenses import export_license_manifests, parse_audio_licenses


def test_parse_all_license_categories_and_nd_rules(tmp_path: Path) -> None:
    lic_file = tmp_path / "audio_licenses.txt"
    lic_file.write_text(
        "\n".join(
            [
                "01/101.mp3",
                "T1 by A1 from Jamendo: http://www.jamendo.com/track/101",
                "Available under a Creative Commons Attribution license: http://creativecommons.org/licenses/by/3.0/",
                "",
                "02/102.mp3",
                "T2 by A2 from Jamendo: http://www.jamendo.com/track/102",
                "Available under a Creative Commons Attribution-Share-Alike license: http://creativecommons.org/licenses/by-sa/3.0/",
                "",
                "03/103.mp3",
                "T3 by A3 from Jamendo: http://www.jamendo.com/track/103",
                "Available under a Creative Commons Attribution-Non-Commercial license: http://creativecommons.org/licenses/by-nc/3.0/",
                "",
                "04/104.mp3",
                "T4 by A4 from Jamendo: http://www.jamendo.com/track/104",
                "Available under a Creative Commons Attribution-Non-Commercial-Share-Alike license: http://creativecommons.org/licenses/by-nc-sa/3.0/",
                "",
                "05/105.mp3",
                "T5 by A5 from Jamendo: http://www.jamendo.com/track/105",
                "Available under a Creative Commons Attribution-No Derivatives license: https://creativecommons.org/licenses/by-nd/4.0",
                "",
                "06/106.mp3",
                "T6 by A6 from Jamendo: http://www.jamendo.com/track/106",
                "Available under a Creative Commons Attribution-Non-Commercial-No Derivatives license: http://creativecommons.org/licenses/by-nc-nd/3.0/",
                "",
                "07/107.mp3",
                "T7 by A7 from Jamendo: http://www.jamendo.com/track/107",
                "Available under License Art Libre: http://artlibre.org/licence/lal/",
                "",
                "08/108.mp3",
                "T8 by A8 from Jamendo: http://www.jamendo.com/track/108",
                "Missing url line",
            ]
        ),
        encoding="utf-8",
    )
    entries, summary = parse_audio_licenses(lic_file)
    assert summary["total_entries"] == 8
    by_cat = {e.license_category: e for e in entries}
    assert by_cat["CC BY"].eligibility_decision == "ELIGIBLE"
    assert by_cat["CC BY-SA"].eligibility_decision == "ELIGIBLE"
    assert by_cat["CC BY-NC"].eligibility_decision == "ELIGIBLE"
    assert by_cat["CC BY-NC-SA"].eligibility_decision == "ELIGIBLE"
    assert by_cat["CC BY-ND"].license_status == "REQUIRES_REVIEW"
    assert by_cat["CC BY-ND"].eligibility_decision == "EXCLUDED"
    assert by_cat["CC BY-NC-ND"].license_status == "REQUIRES_REVIEW"
    assert by_cat["CC BY-NC-ND"].eligibility_decision == "EXCLUDED"
    assert by_cat["Other"].eligibility_decision == "EXCLUDED"
    assert by_cat["Missing"].eligibility_decision == "EXCLUDED"

    all_csv = tmp_path / "audio_licenses.csv"
    exc_csv = tmp_path / "exclusions.csv"
    export_license_manifests(entries, all_csv, exc_csv)
    with exc_csv.open("r", encoding="utf-8") as f:
        exc_rows = list(csv.DictReader(f))
    assert len(exc_rows) == 4


def test_real_license_manifests_integrity() -> None:
    all_csv = Path("data/manifests/audio_licenses.csv")
    exc_csv = Path("data/manifests/exclusions.csv")
    if not (all_csv.is_file() and exc_csv.is_file()):
        pytest.skip("Optional verified MTG-Jamendo license manifests are not present in this clean checkout")

    with all_csv.open("r", encoding="utf-8") as f:
        all_rows = list(csv.DictReader(f))
    with exc_csv.open("r", encoding="utf-8") as f:
        exc_rows = list(csv.DictReader(f))

    assert len(all_rows) == 55701
    assert len(exc_rows) == 18973
    assert all(r["license_category"] in ("CC BY-ND", "CC BY-NC-ND", "Other", "Missing") for r in exc_rows)

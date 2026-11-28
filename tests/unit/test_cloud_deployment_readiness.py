"""Streamlit Community Cloud deployment readiness & clean-clone fallback tests."""

from __future__ import annotations

import ast
import tomllib
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import src.config as cfg
import src.services.analytics_service as svc

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_streamlit_config_dark_navy_theme_and_files_exist() -> None:
    assert (REPO_ROOT / "app.py").is_file()
    assert (REPO_ROOT / "requirements.txt").is_file()
    assert (REPO_ROOT / "requirements-lock.txt").is_file()
    assert (REPO_ROOT / "packages.txt").is_file()

    cfg_toml = tomllib.loads((REPO_ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    theme = cfg_toml["theme"]
    assert theme["base"] == "dark"
    assert theme["backgroundColor"] == "#0B1120"
    assert theme["secondaryBackgroundColor"] == "#111827"
    assert theme["primaryColor"] == "#22D3EE"
    assert theme["textColor"] == "#E2E8F0"

    pkg_bytes = (REPO_ROOT / "packages.txt").read_bytes()
    assert b"\r" not in pkg_bytes, "packages.txt must use Unix LF endings for Debian apt-get"
    pkgs = pkg_bytes.decode("utf-8")
    assert "libsndfile1" in pkgs
    assert "ffmpeg" in pkgs


def test_no_windows_only_imports_in_app_code() -> None:
    forbidden_win_mods = {"msvcrt", "winsound", "winreg", "win32api", "win32com", "ctypes.wintypes"}
    for target in (REPO_ROOT / "app.py", REPO_ROOT / "pages", REPO_ROOT / "dashboard", REPO_ROOT / "src"):
        files = [target] if target.is_file() else sorted(target.rglob("*.py"))
        for f in files:
            src_txt = f.read_text(encoding="utf-8")
            for win_mod in forbidden_win_mods:
                assert f"import {win_mod}" not in src_txt, f"Windows-only import {win_mod} in {f}"


def test_requirements_txt_cross_platform_and_covers_all_app_imports() -> None:
    req_lines = [
        line.strip()
        for line in (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    req_text = "\n".join(req_lines).lower()

    # Forbidden Windows-only, dev-only, or pre-release freeze pins in Cloud requirements.txt
    for forbidden in ("colorama", "pywin32", "debugpy", "ipykernel", "pytest", ".dev"):
        assert forbidden not in req_text, f"Unexpected pin {forbidden!r} in requirements.txt"

    # Map import module names to PyPI requirement names
    import_to_pkg = {
        "joblib": "joblib",
        "librosa": "librosa",
        "matplotlib": "matplotlib",
        "numpy": "numpy",
        "pandas": "pandas",
        "plotly": "plotly",
        "requests": "requests",
        "scipy": "scipy",
        "seaborn": "seaborn",
        "sklearn": "scikit-learn",
        "soundfile": "soundfile",
        "statsmodels": "statsmodels",
        "streamlit": "streamlit",
        "yaml": "pyyaml",
    }
    imported_third_party: set[str] = set()
    for target in (REPO_ROOT / "app.py", REPO_ROOT / "pages", REPO_ROOT / "dashboard", REPO_ROOT / "src"):
        files = [target] if target.is_file() else sorted(target.rglob("*.py"))
        for f in files:
            tree = ast.parse(f.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        top = a.name.split(".")[0]
                        if top in import_to_pkg:
                            imported_third_party.add(top)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    if top in import_to_pkg:
                        imported_third_party.add(top)

    for imp in imported_third_party:
        pkg = import_to_pkg[imp]
        assert pkg in req_text, f"Imported module {imp!r} requires {pkg!r} in requirements.txt"
    assert "pyarrow" in req_text


def test_clean_git_clone_fallback_status_and_license_summary_without_raw_or_manifests(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    # Simulate Streamlit Community Cloud git clone where gitignored data/raw and data/manifests/*.csv are absent
    missing_raw = tmp_path / "missing_raw"
    missing_manifests = tmp_path / "missing_manifests"
    monkeypatch.setattr(cfg, "RAW_METADATA_DIR", missing_raw)
    monkeypatch.setattr(cfg, "MANIFESTS_DIR", missing_manifests)
    monkeypatch.setattr(svc, "RAW_METADATA_DIR", missing_raw)
    monkeypatch.setattr(svc, "MANIFESTS_DIR", missing_manifests)

    st = cfg.inspect_platform_status()
    assert st.metadata_available is True
    assert st.metadata_tracks_count == 55609
    assert st.license_entries_count == 55701
    assert st.license_eligible_count == 36728
    assert st.pilot_candidates_count == 349
    assert st.audio_status == "BLOCKED"
    assert st.phase_2_1_gate == "BLOCKED"
    assert st.phase_2_2_decision == "PARTIALLY_RESOLVED"
    assert st.trained_model_available is False
    assert st.spotify_allowed is False

    lic_summary = svc.get_license_summary_dict()
    assert sum(lic_summary.values()) == 55701
    assert "CC BY-NC-SA" in lic_summary

    for rel in ("app.py", "pages/01_Overview.py", "pages/02_Dataset_Explorer.py", "pages/09_Model_Evaluation.py"):
        at = AppTest.from_file(str(REPO_ROOT / rel), default_timeout=40)
        at.run()
        assert not at.exception, f"Cloud-simulated AppTest failed for {rel}: {at.exception}"
        md_all = " ".join(m.value for m in at.markdown)
        assert "SIÊU DỮ LIỆU ĐÃ XÁC MINH" in md_all
        assert "ĐANG BỊ CHẶN" in md_all

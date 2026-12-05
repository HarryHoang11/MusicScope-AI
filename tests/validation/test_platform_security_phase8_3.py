"""Phase 8.3 platform compatibility, dependency consistency, and Streamlit security tests."""

from __future__ import annotations

import ast
import tomllib
from pathlib import Path
from unittest.mock import MagicMock

import pandas as pd
import pytest

from src.services.analytics_service import (
    MAX_UPLOAD_BYTES,
    analyze_uploaded_audio_bytes,
    filter_metadata_catalog,
)
from dashboard.components.metrics import render_kpi_card

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_filter_metadata_catalog_treats_query_as_literal_string() -> None:
    """Ensure regex metacharacters in user search input cannot crash or trigger ReDoS."""
    df = pd.DataFrame(
        [
            {
                "track_id": "t1",
                "artist_id": "a1",
                "artist_name": "Alpha (Band)",
                "track_title": "Signal [Demo]+",
                "genre_tags": "rock",
                "split": "train",
                "eligibility_decision": "ELIGIBLE",
                "license_category": "CC BY",
                "n_genre_tags": 1,
                "n_instrument_tags": 0,
                "n_mood_theme_tags": 0,
            },
            {
                "track_id": "t2",
                "artist_id": "a2",
                "artist_name": "Beta",
                "track_title": "Calm",
                "genre_tags": "ambient",
                "split": "train",
                "eligibility_decision": "ELIGIBLE",
                "license_category": "CC BY",
                "n_genre_tags": 1,
                "n_instrument_tags": 0,
                "n_mood_theme_tags": 0,
            },
        ]
    )
    out = filter_metadata_catalog(df, artist_query="[Demo]+")
    assert out["track_id"].tolist() == ["t1"]

    # Unclosed brackets / groups must not raise re.error or ArrowInvalid
    out_open = filter_metadata_catalog(df, artist_query="(Band")
    assert out_open["track_id"].tolist() == ["t1"]


def test_render_kpi_card_escapes_html_injection() -> None:
    """Verify KPI card escapes untrusted angle brackets before unsafe_allow_html rendering."""
    mock_col = MagicMock()
    render_kpi_card(
        mock_col,
        label="<script>x</script>",
        value="<b>42</b>",
        subtitle="<img src=x onerror=alert(1)>",
    )
    rendered_html = mock_col.markdown.call_args.args[0]
    assert "<script>" not in rendered_html
    assert "<img" not in rendered_html
    assert "&lt;script&gt;x&lt;/script&gt;" in rendered_html
    assert "&lt;b&gt;42&lt;/b&gt;" in rendered_html
    assert "&lt;img src=x onerror=alert(1)&gt;" in rendered_html


def test_streamlit_config_enforces_xsrf_and_upload_limit() -> None:
    """Verify .streamlit/config.toml enforces XSRF and matches backend 50 MB upload cap."""
    cfg = tomllib.loads((REPO_ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert cfg["client"]["showSidebarNavigation"] is False
    assert cfg["browser"]["gatherUsageStats"] is False
    assert cfg["server"]["enableXsrfProtection"] is True
    assert cfg["server"]["maxUploadSize"] == MAX_UPLOAD_BYTES // (1024 * 1024)


def test_upload_validation_rejects_disallowed_extensions_traversal_and_oversize() -> None:
    """Ensure upload gatekeeper blocks dangerous extensions, empty files, and >50 MB buffers."""
    with pytest.raises(ValueError, match="Unsupported audio format"):
        analyze_uploaded_audio_bytes(b"payload", "../../evil.exe")

    with pytest.raises(ValueError, match="empty"):
        analyze_uploaded_audio_bytes(b"", "clip.wav")

    with pytest.raises(ValueError, match="exceeds 50 MB"):
        analyze_uploaded_audio_bytes(b"a" * (MAX_UPLOAD_BYTES + 1), "large.wav")


def test_runtime_code_avoids_removed_py312_stdlib_and_syncs_pyproject_deps() -> None:
    """Verify zero removed/deprecated Python 3.12 stdlib modules and synced dependency specs."""
    forbidden_stdlib = {
        "aifc",
        "asynchat",
        "asyncore",
        "audioop",
        "cgi",
        "cgitb",
        "chunk",
        "crypt",
        "distutils",
        "imghdr",
        "imp",
        "mailcap",
        "msilib",
        "nis",
        "nntplib",
        "ossaudiodev",
        "pipes",
        "smtpd",
        "sndhdr",
        "spwd",
        "sunau",
        "telnetlib",
        "uu",
        "xdrlib",
    }
    runtime_files = [REPO_ROOT / "app.py"] + [
        p
        for folder in ("src", "dashboard", "pages")
        for p in sorted((REPO_ROOT / folder).rglob("*.py"))
    ]
    for path in runtime_files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in forbidden_stdlib
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                assert node.module.split(".")[0] not in forbidden_stdlib

    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    req_lines = {
        line.strip()
        for line in (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    }
    py_deps = set(pyproject["project"]["dependencies"])
    assert req_lines == py_deps

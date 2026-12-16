"""Validate schema, execution outputs, and honest status banners across all 5 notebooks."""

from __future__ import annotations

from pathlib import Path

import pytest

EXPECTED_NOTEBOOKS = [
    "notebooks/01_dataset_exploration.ipynb",
    "notebooks/02_audio_feature_analysis.ipynb",
    "notebooks/03_statistical_analysis.ipynb",
    "notebooks/04_clustering_and_pca.ipynb",
    "notebooks/05_genre_classification.ipynb",
]


@pytest.mark.parametrize("nb_path", EXPECTED_NOTEBOOKS)
def test_notebook_schema_executed_cleanly_without_errors(nb_path: str) -> None:
    nbformat = pytest.importorskip(
        "nbformat", reason="nbformat is an optional notebook validation dependency"
    )
    p = Path(nb_path)
    assert p.is_file(), f"Missing notebook: {nb_path}"
    with p.open("r", encoding="utf-8") as handle:
        nb = nbformat.read(handle, as_version=4)

    assert len(nb.cells) >= 4
    assert nb.metadata.get("kernelspec", {}).get("language") == "python"

    code_cells = [c for c in nb.cells if c.cell_type == "code"]
    assert len(code_cells) >= 3
    for cell in code_cells:
        assert cell.get("execution_count") is not None, f"Unexecuted code cell in {nb_path}"
        for out in cell.get("outputs", []):
            assert out.get("output_type") != "error", f"Notebook error in {nb_path}: {out.get('evalue')}"


@pytest.mark.parametrize("nb_path", EXPECTED_NOTEBOOKS[1:])
def test_audio_and_ml_notebooks_explicitly_mark_synthetic_preview(nb_path: str) -> None:
    text = Path(nb_path).read_text(encoding="utf-8")
    assert "DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA)" in text

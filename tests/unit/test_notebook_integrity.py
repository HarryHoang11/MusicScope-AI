"""Static integrity checks for the five project analysis notebooks."""
from __future__ import annotations

from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOKS = (
    "01_dataset_exploration.ipynb",
    "02_audio_feature_analysis.ipynb",
    "03_statistical_analysis.ipynb",
    "04_clustering_and_pca.ipynb",
    "05_genre_classification.ipynb",
)


def test_all_analysis_notebooks_are_valid_and_code_cells_compile() -> None:
    notebook_dir = ROOT / "notebooks"
    assert notebook_dir.is_dir()

    for filename in NOTEBOOKS:
        path = notebook_dir / filename
        assert path.is_file(), f"Missing analysis notebook: {filename}"
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)

        code_cells = [
            (index, cell.source)
            for index, cell in enumerate(notebook.cells)
            if cell.cell_type == "code"
        ]
        assert code_cells, f"{filename} has no executable code cells"

        for index, source in code_cells:
            compile(source, f"{filename}:cell-{index}", "exec")

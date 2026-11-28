"""Build and integrity-verify the clean release archive dist/MusicScope_AI_Complete.zip."""

from __future__ import annotations

import hashlib
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = ROOT / "dist"
ZIP_PATH = DIST_DIR / "MusicScope_AI_Complete.zip"
SHA_PATH = DIST_DIR / "MusicScope_AI_SHA256.txt"

EXCLUDED_TOP_DIRS = {
    ".venv",
    ".git",
    "dist",
    "tmp",
    "temp_uploads",
}

EXCLUDED_REL_PREFIXES = (
    "data/raw/audio",
    "data/interim",
    "models/trained",
)

EXCLUDED_DIR_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".ipynb_checkpoints",
    ".vscode",
    ".idea",
}

EXCLUDED_EXTENSIONS = {".pyc", ".pyo", ".pyd", ".log", ".tar", ".mp3"}


def should_include(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    parts = rel.parts
    if not parts:
        return False
    if parts[0] in EXCLUDED_TOP_DIRS:
        return False
    if any(part in EXCLUDED_DIR_NAMES for part in parts):
        return False
    rel_posix = rel.as_posix()
    for prefix in EXCLUDED_REL_PREFIXES:
        if rel_posix == prefix or rel_posix.startswith(prefix + "/"):
            return False
    if rel_posix == ".streamlit/secrets.toml":
        return False
    if path.suffix.lower() in EXCLUDED_EXTENSIONS:
        return False
    return True


def build_release_zip() -> dict[str, object]:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    tmp_zip = DIST_DIR / "MusicScope_AI_Complete.zip.tmp"
    if tmp_zip.exists():
        tmp_zip.unlink()

    included_files: list[Path] = []
    for item in sorted(ROOT.rglob("*")):
        if item.is_file() and should_include(item):
            included_files.append(item)

    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for file_path in included_files:
            arcname = file_path.relative_to(ROOT).as_posix()
            zf.write(file_path, arcname=arcname)

    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    tmp_zip.rename(ZIP_PATH)

    # Verify CRC integrity
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP CRC verification failed at entry: {bad}")
        namelist = zf.namelist()

    # Forbidden pattern check inside final archive
    forbidden_hits = [
        name
        for name in namelist
        if name.startswith(".venv/")
        or name.startswith(".git/")
        or "__pycache__" in name
        or ".pytest_cache" in name
        or name.startswith("data/interim/")
        or name.startswith("data/raw/audio/")
        or name.startswith("models/trained/")
        or name == ".streamlit/secrets.toml"
        or name.endswith((".mp3", ".tar", ".pyc"))
    ]
    if forbidden_hits:
        raise RuntimeError(f"Forbidden entries leaked into ZIP: {forbidden_hits[:10]}")

    # Compute SHA-256
    digest = hashlib.sha256()
    with ZIP_PATH.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    sha_hex = digest.hexdigest()
    SHA_PATH.write_text(f"{sha_hex}  {ZIP_PATH.name}\n", encoding="utf-8")

    # Quick clean extract & key-structure smoke check
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_root = Path(tmpdir)
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            zf.extractall(tmp_root)
        required = [
            "app.py",
            "README.md",
            "pyproject.toml",
            "requirements-lock.txt",
            "pages/01_Overview.py",
            "pages/09_Model_Evaluation.py",
            "pages/10_Audio_Analyzer.py",
            "notebooks/01_dataset_exploration.ipynb",
            "notebooks/05_genre_classification.ipynb",
            "outputs/charts/01_dataset_overview.png",
            "outputs/reports/final_research_report.md",
            "docs/MODEL_CARD.md",
        ]
        missing = [r for r in required if not (tmp_root / r).is_file()]
        if missing:
            raise RuntimeError(f"Missing required files inside extracted archive: {missing}")

    size_mb = round(ZIP_PATH.stat().st_size / (1024 * 1024), 2)
    return {
        "zip_path": str(ZIP_PATH),
        "sha256_path": str(SHA_PATH),
        "sha256": sha_hex,
        "file_count": len(namelist),
        "size_mb": size_mb,
        "crc_test": "PASS",
        "extract_check": "PASS",
    }


if __name__ == "__main__":
    summary = build_release_zip()
    for k, v in summary.items():
        print(f"{k}: {v}")

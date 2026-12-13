"""Build and integrity-verify the clean release archive dist/MusicScope_AI_Complete.zip."""

from __future__ import annotations

import hashlib
import re
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = ROOT / "dist"
ZIP_PATH = DIST_DIR / "MusicScope_AI_Complete.zip"
SHA_PATH = DIST_DIR / "MusicScope_AI_SHA256.txt"

EXCLUDED_TOP_DIRS = {
    ".venv",
    "venv",
    "env",
    ".git",
    "dist",
    "tmp",
    "temp_uploads",
}

EXCLUDED_REL_PREFIXES = (
    "data/raw",
    "data/interim",
    "data/backup",
    "data/processed/cache",
    "models/trained",
    "models/experiments",
    "models/artifacts",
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

EXCLUDED_EXACT_FILENAMES = {
    ".ds_store",
    "thumbs.db",
    ".streamlit/secrets.toml",
}

EXCLUDED_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".pyd",
    ".log",
    ".tmp",
    ".mp3",
    ".wav",
    ".flac",
    ".ogg",
    ".aiff",
    ".aac",
    ".m4a",
    ".tar",
    ".gz",
    ".tgz",
    ".bz2",
    ".xz",
    ".zip",
    ".7z",
    ".rar",
    ".parquet",
    ".npz",
    ".npy",
    ".joblib",
    ".pkl",
    ".pickle",
    ".pt",
    ".pth",
    ".ckpt",
    ".h5",
    ".hdf5",
    ".tfrecord",
    ".db",
    ".sqlite",
}

MULTIPART_ARCHIVE_RE = re.compile(r"\.(?:z\d{2}|zip\.\d{3}|tar\.(?:gz|bz2|xz)|\d{3})$", re.IGNORECASE)
PROHIBITED_DATASET_IDENTITIES = ("openmic", "msd", "millionsong", "million_song", "echonest")
RESEARCH_ONLY_DATASET_ASSET_IDENTITIES = ("gtzan",)
DATASET_SCOPED_TOP_DIRS = {"data", "models", "datasets", "external", "downloads", "archives", "assets"}
_TOKEN_PATTERNS = {
    tok: re.compile(rf"(?:^|[^a-z]){re.escape(tok)}(?:[^a-z]|$)")
    for tok in (*PROHIBITED_DATASET_IDENTITIES, *RESEARCH_ONLY_DATASET_ASSET_IDENTITIES)
}


def _has_dataset_token(text: str, tokens: tuple[str, ...]) -> bool:
    """Match dataset tokens at non-letter boundaries so benign substrings are allowed."""
    norm = re.sub(r"[^a-z0-9]+", "_", text.lower())
    return any(_TOKEN_PATTERNS[tok].search(norm) is not None for tok in tokens)


def _is_generated_manifest_dump(rel_lower: str) -> bool:
    """Exclude generated raw CSV manifest dumps while preserving JSON governance manifests."""
    return rel_lower.startswith("data/manifests/") and rel_lower.endswith(".csv")


def should_include(path: Path, root: Path | None = None) -> bool:
    """Determine whether a repository file is eligible for inclusion in public release archives."""
    base_root = (root if root is not None else ROOT).resolve()
    try:
        resolved_path = path.resolve()
        rel = resolved_path.relative_to(base_root)
    except ValueError:
        return False

    if not path.is_file() or path.is_symlink():
        return False

    parts = rel.parts
    if not parts:
        return False
    parts_lower = [part.lower() for part in parts]
    if parts_lower[0] in EXCLUDED_TOP_DIRS:
        return False
    if any(part in EXCLUDED_DIR_NAMES for part in parts_lower):
        return False

    rel_posix = rel.as_posix()
    rel_lower = rel_posix.lower()
    filename = path.name
    filename_lower = filename.lower()
    if filename_lower in EXCLUDED_EXACT_FILENAMES or rel_lower in EXCLUDED_EXACT_FILENAMES:
        return False
    if filename_lower.startswith("._"):
        return False

    for prefix in EXCLUDED_REL_PREFIXES:
        if rel_lower == prefix or rel_lower.startswith(prefix + "/"):
            return False

    if path.suffix.lower() in EXCLUDED_EXTENSIONS or MULTIPART_ARCHIVE_RE.search(filename):
        return False

    # Enforce dataset-identity and generated manifest CSV exclusions inside dataset/model/asset paths
    if parts_lower[0] in DATASET_SCOPED_TOP_DIRS:
        if _is_generated_manifest_dump(rel_lower):
            return False
        if _has_dataset_token(rel_lower, PROHIBITED_DATASET_IDENTITIES):
            return False
        if _has_dataset_token(rel_lower, RESEARCH_ONLY_DATASET_ASSET_IDENTITIES):
            return False

    return True


def collect_release_files(root: Path | None = None) -> list[Path]:
    """Collect sorted repository-relative files eligible for release packaging."""
    base_root = (root if root is not None else ROOT).resolve()
    included_files: list[Path] = []
    for item in sorted(base_root.rglob("*")):
        if item.is_file() and should_include(item, root=base_root):
            included_files.append(item)
    return included_files


def _find_forbidden_archive_entries(namelist: list[str]) -> list[str]:
    bad: list[str] = []
    for name in namelist:
        p = Path(name)
        parts_lower = [part.lower() for part in p.parts]
        name_lower = name.lower()
        p_name_lower = p.name.lower()
        if (
            not parts_lower
            or parts_lower[0] in EXCLUDED_TOP_DIRS
            or any(part in EXCLUDED_DIR_NAMES for part in parts_lower)
            or p_name_lower in EXCLUDED_EXACT_FILENAMES
            or name_lower in EXCLUDED_EXACT_FILENAMES
            or p_name_lower.startswith("._")
            or any(name_lower == pref or name_lower.startswith(pref + "/") for pref in EXCLUDED_REL_PREFIXES)
            or p.suffix.lower() in EXCLUDED_EXTENSIONS
            or bool(MULTIPART_ARCHIVE_RE.search(p.name))
            or _is_generated_manifest_dump(name_lower)
            or (parts_lower[0] in DATASET_SCOPED_TOP_DIRS and _has_dataset_token(name_lower, PROHIBITED_DATASET_IDENTITIES))
            or (
                parts_lower[0] in DATASET_SCOPED_TOP_DIRS
                and _has_dataset_token(name_lower, RESEARCH_ONLY_DATASET_ASSET_IDENTITIES)
            )
        ):
            bad.append(name)
    return bad


def build_release_zip(
    root: Path | None = None,
    dist_dir: Path | None = None,
    *,
    dry_run: bool = False,
) -> dict[str, object]:
    base_root = (root if root is not None else ROOT).resolve()
    target_dist = (dist_dir if dist_dir is not None else (base_root / "dist")).resolve()
    zip_path = target_dist / ZIP_PATH.name
    sha_path = target_dist / SHA_PATH.name

    included_files = collect_release_files(root=base_root)
    rel_names = [p.resolve().relative_to(base_root).as_posix() for p in included_files]

    if dry_run:
        forbidden_hits = _find_forbidden_archive_entries(rel_names)
        if forbidden_hits:
            raise RuntimeError(f"Forbidden entries detected in dry-run collection: {forbidden_hits[:10]}")
        return {
            "dry_run": True,
            "file_count": len(rel_names),
            "included_files": rel_names,
        }

    target_dist.mkdir(parents=True, exist_ok=True)
    tmp_zip = target_dist / f"{ZIP_PATH.name}.tmp"
    if tmp_zip.exists():
        tmp_zip.unlink()

    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for file_path, arcname in zip(included_files, rel_names):
            zf.write(file_path, arcname=arcname)

    if zip_path.exists():
        zip_path.unlink()
    tmp_zip.rename(zip_path)

    # Verify CRC integrity
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP CRC verification failed at entry: {bad}")
        namelist = zf.namelist()

    # Forbidden pattern check inside final archive
    forbidden_hits = _find_forbidden_archive_entries(namelist)
    if forbidden_hits:
        raise RuntimeError(f"Forbidden entries leaked into ZIP: {forbidden_hits[:10]}")

    # Compute SHA-256
    digest = hashlib.sha256()
    with zip_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    sha_hex = digest.hexdigest()
    sha_path.write_text(f"{sha_hex}  {zip_path.name}\n", encoding="utf-8")

    # Quick clean extract & key-structure smoke check when packaging main repo
    extract_status = "SKIPPED_CUSTOM_ROOT"
    if root is None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            with zipfile.ZipFile(zip_path, "r") as zf:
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
        extract_status = "PASS"

    size_mb = round(zip_path.stat().st_size / (1024 * 1024), 2)
    return {
        "zip_path": str(zip_path),
        "sha256_path": str(sha_path),
        "sha256": sha_hex,
        "file_count": len(namelist),
        "size_mb": size_mb,
        "crc_test": "PASS",
        "extract_check": extract_status,
    }


if __name__ == "__main__":
    summary = build_release_zip()
    for k, v in summary.items():
        print(f"{k}: {v}")

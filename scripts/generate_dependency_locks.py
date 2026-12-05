#!/usr/bin/env python
"""Generate a platform-specific, hash-pinned Python dependency lock from pyproject.toml."""
from __future__ import annotations

import argparse
import shutil
import subprocess  # nosec B404 - required to invoke the pinned pip-compile CLI without a shell
import tempfile
import tomllib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROJECT_FILE = ROOT / "pyproject.toml"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, help="Output lockfile path")
    args = parser.parse_args()

    config = tomllib.loads(PROJECT_FILE.read_text(encoding="utf-8"))
    build_requirements = config.get("build-system", {}).get("requires", [])
    project = config.get("project", {})
    runtime_requirements = project.get("dependencies", [])
    dev_requirements = project.get("optional-dependencies", {}).get("dev", [])

    requirements = [*build_requirements, *runtime_requirements, *dev_requirements]
    if not requirements:
        raise SystemExit("No dependency requirements found in pyproject.toml")

    compiler = shutil.which("pip-compile")
    if compiler is None:
        raise SystemExit("pip-compile is unavailable; install the pinned pip-tools generator first")

    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="musicscope-lock-") as temp_dir:
        input_file = Path(temp_dir) / "requirements-ci.in"
        header = [
            "# Generated from pyproject.toml by scripts/generate_dependency_locks.py.",
            "# Includes build-system, runtime, and [dev] dependencies.",
            "",
        ]
        input_file.write_text("\n".join([*header, *requirements, ""]), encoding="utf-8")
        command = [
            compiler,
            "--resolver=backtracking",
            "--generate-hashes",
            "--allow-unsafe",
            "--strip-extras",
            "--no-header",
            "--output-file",
            str(output),
            str(input_file),
        ]
        print("Generating platform-specific lock:")
        print(" ".join(command))
        # The executable is resolved from the controlled CI environment; argv is a list and shell is never enabled.
        subprocess.run(command, cwd=ROOT, check=True)  # nosec B603 - fixed argv, no shell, checked exit status

        # pip-compile records the temporary input path in provenance comments.
        # Normalize it so committed lockfiles do not contain runner-specific paths.
        lock_text = output.read_text(encoding="utf-8")
        lock_text = lock_text.replace(str(input_file), "pyproject.toml")
        lock_text = lock_text.replace(input_file.as_posix(), "pyproject.toml")
        output.write_text(lock_text, encoding="utf-8", newline="\n")

    print(f"Generated {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

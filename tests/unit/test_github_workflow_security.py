"""Regression tests for the GitHub Actions static security audit."""

from __future__ import annotations

from pathlib import Path

from scripts.audit_github_workflows import audit_workflows

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_repository_workflows_pass_static_security_audit() -> None:
    assert audit_workflows(REPO_ROOT / ".github" / "workflows") == []


def test_audit_rejects_mutable_action_reference_and_global_write_permission(tmp_path: Path) -> None:
    workflow = tmp_path / "unsafe.yml"
    workflow.write_text(
        """name: Unsafe example
on:
  push:
permissions:
  contents: write
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Checkout\n        uses: actions/checkout@v4
""",
        encoding="utf-8",
    )

    findings = audit_workflows(tmp_path)
    rules = {finding["rule"] for finding in findings}
    assert "least-privilege" in rules
    assert "immutable-action-reference" in rules


def test_audit_rejects_missing_job_timeout(tmp_path: Path) -> None:
    workflow = tmp_path / "no-timeout.yml"
    workflow.write_text(
        """name: Missing timeout
on:
  push:
permissions:
  contents: read
concurrency:
  group: test
jobs:
  check:
    runs-on: ubuntu-latest
    steps: []
""",
        encoding="utf-8",
    )

    findings = audit_workflows(tmp_path)
    assert any(finding["rule"] == "job-timeout" for finding in findings)

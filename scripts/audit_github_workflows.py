"""Static security checks for GitHub Actions workflow configuration."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import yaml


SHA_PIN = re.compile(r"^[^@]+@[0-9a-f]{40}$")


def audit_workflows(workflows_dir: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    workflow_files = sorted(workflows_dir.glob("*.yml")) + sorted(workflows_dir.glob("*.yaml"))
    if not workflow_files:
        return [{"file": str(workflows_dir), "rule": "workflow-files-present", "detail": "No workflow YAML files found."}]

    for path in workflow_files:
        relative = path.name
        raw = path.read_text(encoding="utf-8")
        try:
            document = yaml.safe_load(raw)
        except yaml.YAMLError as exc:
            findings.append({"file": relative, "rule": "valid-yaml", "detail": str(exc).splitlines()[0]})
            continue
        if not isinstance(document, dict):
            findings.append({"file": relative, "rule": "workflow-object", "detail": "Workflow root must be a YAML mapping."})
            continue

        permissions = document.get("permissions", {})
        if not isinstance(permissions, dict):
            findings.append({"file": relative, "rule": "least-privilege", "detail": "Top-level permissions must be explicit and granular."})
        else:
            if permissions.get("contents") != "read":
                findings.append({"file": relative, "rule": "least-privilege", "detail": "Top-level contents permission must be read."})
            broad = [key for key, value in permissions.items() if value in {"write", "write-all"}]
            if broad:
                findings.append({"file": relative, "rule": "least-privilege", "detail": f"Write permissions must be job-scoped, not workflow-wide: {', '.join(broad)}."})

        if "pull_request_target:" in raw:
            findings.append({"file": relative, "rule": "untrusted-pull-request", "detail": "pull_request_target requires a separate security review."})

        for match in re.finditer(r"(?m)^\s+uses:\s*([^\s#]+)", raw):
            reference = match.group(1)
            if reference.startswith("./"):
                continue
            if not SHA_PIN.fullmatch(reference):
                findings.append({"file": relative, "rule": "immutable-action-reference", "detail": f"Action is not pinned to a full 40-character SHA: {reference}."})

        if "concurrency:" not in raw:
            findings.append({"file": relative, "rule": "concurrency-control", "detail": "Workflow must define a concurrency group."})

        jobs = document.get("jobs", {})
        if not isinstance(jobs, dict) or not jobs:
            findings.append({"file": relative, "rule": "jobs-present", "detail": "Workflow must define at least one job."})
        else:
            for job_id, job in jobs.items():
                if not isinstance(job, dict) or not isinstance(job.get("timeout-minutes"), int):
                    findings.append({"file": relative, "rule": "job-timeout", "detail": f"Job {job_id!r} must define timeout-minutes."})
                job_permissions = job.get("permissions", {})
                if isinstance(job_permissions, dict):
                    for key, value in job_permissions.items():
                        if value in {"write", "write-all"} and job_id != "commit-locks":
                            findings.append({"file": relative, "rule": "scoped-write-permission", "detail": f"Unexpected write permission {key!r} in job {job_id!r}."})

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workflows-dir", type=Path, default=Path(".github/workflows"))
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    args = parser.parse_args()
    findings = audit_workflows(args.workflows_dir)
    if args.json:
        print(json.dumps({"status": "PASS" if not findings else "FAIL", "findings": findings}, indent=2))
    elif findings:
        for finding in findings:
            print(f"[FAIL] {finding['file']} [{finding['rule']}]: {finding['detail']}")
    else:
        print(f"[PASS] Audited {len(list(args.workflows_dir.glob('*.yml'))) + len(list(args.workflows_dir.glob('*.yaml')))} workflow files.")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())

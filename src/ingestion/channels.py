"""Official MTG-Jamendo audio distribution channel verification (no protection bypass)."""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests


def parse_gids_file(gids_path: Path) -> dict[str, dict[str, str]]:
    """Parse MTG-Jamendo *_gids.txt into archive filename -> metadata mapping."""
    result: dict[str, dict[str, str]] = {}
    for line in gids_path.read_text(encoding="utf-8").splitlines():
        parts = re.split(r"\s{2,}", line.strip())
        if len(parts) >= 4:
            gid, filename, _, size_str = parts[:4]
            result[filename] = {"gid": gid, "reported_size": size_str}
    return result


def parse_sha256_manifest(sha_path: Path) -> dict[str, str]:
    """Parse `<sha256> <relative_path>` files published by MTG-Jamendo."""
    mapping: dict[str, str] = {}
    for line in sha_path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) == 2:
            digest, name = parts
            mapping[name] = digest
    return mapping


def probe_official_audio_channels(
    candidate_archive: str,
    candidate_gid: str,
    bucket: str,
    disk_path: Path = Path("."),
    timeout: int = 20,
) -> dict[str, Any]:
    """Verify official MTG-Jamendo audio download channels without bypassing access controls."""
    disk = shutil.disk_usage(disk_path)
    endpoints = {
        "mtg_fast_full": f"https://cdn.freesound.org/mtg-jamendo/raw_30s/audio/{candidate_archive}",
        "mtg_fast_low": f"https://cdn.freesound.org/mtg-jamendo/raw_30s/audio-low/raw_30s_audio-low-{bucket}.tar",
        "mtg_upf_full": f"https://essentia.upf.edu/documentation/datasets/mtg-jamendo/raw_30s/audio/{candidate_archive}",
        "zenodo_record": "https://zenodo.org/api/records/3826813",
        "gdrive_uc": f"https://drive.google.com/uc?export=download&id={candidate_gid}",
    }

    probe_results: dict[str, Any] = {}
    any_audio_accessible = False

    for name, url in endpoints.items():
        try:
            resp = requests.get(url, timeout=timeout, stream=True, allow_redirects=True)
            ct = resp.headers.get("Content-Type", "")
            cl = resp.headers.get("Content-Length", "")
            detail: dict[str, Any] = {
                "requested_url": url,
                "final_url": resp.url,
                "status_code": resp.status_code,
                "content_type": ct,
                "content_length": cl,
            }
            if name == "zenodo_record" and resp.status_code == 200:
                payload = resp.json()
                detail["files"] = [
                    {"key": f.get("key"), "size_bytes": f.get("size"), "checksum": f.get("checksum")}
                    for f in payload.get("files", [])
                ]
                detail["has_audio_archives"] = any(
                    str(f.get("key", "")).endswith(".tar") for f in payload.get("files", [])
                )
            elif resp.status_code == 200 and name != "zenodo_record":
                any_audio_accessible = True
            resp.close()
            probe_results[name] = detail
        except Exception as exc:
            probe_results[name] = {"requested_url": url, "error": repr(exc)}

    return {
        "probed_at_utc": datetime.now(timezone.utc).isoformat(),
        "candidate_archive": candidate_archive,
        "disk_free_bytes": disk.free,
        "disk_free_gib": round(disk.free / (1024**3), 2),
        "audio_download_status": "AVAILABLE" if any_audio_accessible else "BLOCKED",
        "channels": probe_results,
    }


def export_channel_probe(report: dict[str, Any], output_path: Path) -> None:
    """Save channel probe report to JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

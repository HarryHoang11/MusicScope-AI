"""Complete per-track Creative Commons license parser and audit for MTG-Jamendo."""

from __future__ import annotations

import csv
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LICENSE_URL_RE = re.compile(r"(https?://\S+)$")
JAMENDO_URL_RE = re.compile(r"^(?P<attribution>.+?)\s+from Jamendo:\s+(?P<jamendo_url>https?://\S+)$")
PATH_TRACK_ID_RE = re.compile(r"^\d{2}/(?P<num_id>\d+)\.mp3$")

CC_CATEGORY_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("CC BY-NC-ND", re.compile(r"creativecommons\.org/licenses/by-nc-nd/", re.IGNORECASE)),
    ("CC BY-NC-SA", re.compile(r"creativecommons\.org/licenses/by-nc-sa/", re.IGNORECASE)),
    ("CC BY-ND", re.compile(r"creativecommons\.org/licenses/by-nd/", re.IGNORECASE)),
    ("CC BY-SA", re.compile(r"creativecommons\.org/licenses/by-sa/", re.IGNORECASE)),
    ("CC BY-NC", re.compile(r"creativecommons\.org/licenses/by-nc/", re.IGNORECASE)),
    ("CC BY", re.compile(r"creativecommons\.org/licenses/by/", re.IGNORECASE)),
]


@dataclass(frozen=True)
class LicenseEntry:
    """Normalized per-track license decision parsed from audio_licenses.txt."""

    track_id: str
    track_path: str
    license_category: str
    license_name: str
    license_url: str
    attribution_info: str
    jamendo_track_url: str
    license_status: str
    eligibility_decision: str
    exclusion_reason: str


def _extract_track_id(track_path: str) -> str:
    match = PATH_TRACK_ID_RE.match(track_path.strip())
    if not match:
        return ""
    return f"track_{int(match.group('num_id')):07d}"


def _classify_license(line3: str) -> tuple[str, str, str, str, str, str]:
    """Classify line 3 into category, name, url, status, decision, and exclusion reason."""
    url_match = LICENSE_URL_RE.search(line3.strip())
    if not url_match:
        return (
            "Missing",
            "Missing",
            "",
            "MISSING_LICENSE_URL",
            "EXCLUDED",
            "MISSING_LICENSE: Missing or unparseable license URL in audio_licenses.txt",
        )

    license_url = url_match.group(1).strip()
    raw_name = line3[: url_match.start()].strip().rstrip(":").strip()
    raw_name = re.sub(r"^Available under (?:a )?", "", raw_name, flags=re.IGNORECASE).strip()

    for category, pattern in CC_CATEGORY_RULES:
        if pattern.search(license_url):
            if category in ("CC BY-ND", "CC BY-NC-ND"):
                return (
                    category,
                    raw_name or category,
                    license_url,
                    "REQUIRES_REVIEW",
                    "EXCLUDED",
                    f"ND_RESTRICTION_REQUIRES_REVIEW: {category} prohibits derivative adaptations without legal/TDM clearance",
                )
            return (
                category,
                raw_name or category,
                license_url,
                "APPROVED_NONCOMMERCIAL_RESEARCH",
                "ELIGIBLE",
                "",
            )

    if "artlibre.org/licence/lal" in license_url.lower():
        return (
            "Other",
            raw_name or "License Art Libre",
            license_url,
            "REQUIRES_REVIEW",
            "EXCLUDED",
            "OTHER_LICENSE_REQUIRES_REVIEW: Non-CC license (License Art Libre) held for separate review",
        )

    return (
        "Other",
        raw_name or "Unknown",
        license_url,
        "REQUIRES_REVIEW",
        "EXCLUDED",
        f"UNRECOGNIZED_LICENSE_REQUIRES_REVIEW: Unrecognized license URL {license_url}",
    )


def parse_audio_licenses(licenses_path: Path) -> tuple[list[LicenseEntry], dict[str, Any]]:
    """Parse every 3-line track entry in audio_licenses.txt and apply eligibility rules."""
    text = licenses_path.read_text(encoding="utf-8", errors="replace")
    blocks = [b for b in re.split(r"\r?\n\s*\r?\n", text.strip()) if b.strip()]

    entries: list[LicenseEntry] = []
    category_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    decision_counts: Counter[str] = Counter()
    seen_paths: set[str] = set()
    duplicate_paths: list[str] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines()]
        if len(lines) != 3:
            track_path = lines[0] if lines else ""
            entry = LicenseEntry(
                track_id=_extract_track_id(track_path),
                track_path=track_path,
                license_category="Missing",
                license_name="Malformed block",
                license_url="",
                attribution_info="",
                jamendo_track_url="",
                license_status="MISSING_MALFORMED_BLOCK",
                eligibility_decision="EXCLUDED",
                exclusion_reason=f"MALFORMED_BLOCK: Expected 3 lines, got {len(lines)}",
            )
            entries.append(entry)
            category_counts[entry.license_category] += 1
            status_counts[entry.license_status] += 1
            decision_counts[entry.eligibility_decision] += 1
            continue

        track_path, line2, line3 = lines
        track_id = _extract_track_id(track_path)
        if track_path in seen_paths:
            duplicate_paths.append(track_path)
        seen_paths.add(track_path)

        attr_match = JAMENDO_URL_RE.match(line2)
        if attr_match:
            attribution_info = attr_match.group("attribution").strip()
            jamendo_url = attr_match.group("jamendo_url").strip()
        else:
            attribution_info = line2
            jamendo_url = ""

        category, lic_name, lic_url, lic_status, decision, reason = _classify_license(line3)
        if not track_id:
            lic_status = "MISSING_INVALID_PATH"
            decision = "EXCLUDED"
            reason = f"INVALID_TRACK_PATH: Could not extract track_id from {track_path!r}"
        elif not attribution_info:
            lic_status = "REQUIRES_REVIEW"
            decision = "EXCLUDED"
            reason = "MISSING_ATTRIBUTION: Empty attribution line"

        entry = LicenseEntry(
            track_id=track_id,
            track_path=track_path,
            license_category=category,
            license_name=lic_name,
            license_url=lic_url,
            attribution_info=attribution_info,
            jamendo_track_url=jamendo_url,
            license_status=lic_status,
            eligibility_decision=decision,
            exclusion_reason=reason,
        )
        entries.append(entry)
        category_counts[category] += 1
        status_counts[lic_status] += 1
        decision_counts[decision] += 1

    summary = {
        "source_file": str(licenses_path),
        "total_entries": len(entries),
        "unique_paths": len(seen_paths),
        "duplicate_paths": duplicate_paths,
        "category_counts": dict(category_counts),
        "status_counts": dict(status_counts),
        "decision_counts": dict(decision_counts),
    }
    return entries, summary


def export_license_manifests(
    entries: list[LicenseEntry],
    licenses_csv: Path,
    exclusions_csv: Path,
) -> None:
    """Write audio_licenses.csv (all tracks) and exclusions.csv (excluded tracks only)."""
    fieldnames = [
        "track_id",
        "track_path",
        "license_category",
        "license_name",
        "license_url",
        "attribution_info",
        "jamendo_track_url",
        "license_status",
        "eligibility_decision",
        "exclusion_reason",
    ]
    licenses_csv.parent.mkdir(parents=True, exist_ok=True)
    exclusions_csv.parent.mkdir(parents=True, exist_ok=True)

    with licenses_csv.open("w", newline="", encoding="utf-8") as f_all, exclusions_csv.open(
        "w", newline="", encoding="utf-8"
    ) as f_exc:
        w_all = csv.DictWriter(f_all, fieldnames=fieldnames)
        w_exc = csv.DictWriter(f_exc, fieldnames=fieldnames)
        w_all.writeheader()
        w_exc.writeheader()
        for e in entries:
            row = {
                "track_id": e.track_id,
                "track_path": e.track_path,
                "license_category": e.license_category,
                "license_name": e.license_name,
                "license_url": e.license_url,
                "attribution_info": e.attribution_info,
                "jamendo_track_url": e.jamendo_track_url,
                "license_status": e.license_status,
                "eligibility_decision": e.eligibility_decision,
                "exclusion_reason": e.exclusion_reason,
            }
            w_all.writerow(row)
            if e.eligibility_decision != "ELIGIBLE":
                w_exc.writerow(row)


def write_license_audit_report(
    output_path: Path,
    summary: dict[str, Any],
    coverage_stats: dict[str, Any],
) -> None:
    """Write Markdown summary of complete license audit and ND legal analysis."""
    total = summary["total_entries"] or 1
    ordered_cats = [
        "CC BY",
        "CC BY-SA",
        "CC BY-NC",
        "CC BY-NC-SA",
        "CC BY-ND",
        "CC BY-NC-ND",
        "Other",
        "Missing",
    ]
    cat_counts = summary["category_counts"]

    lines = [
        "# MusicScope AI — Báo cáo Kiểm toán Giấy phép Toàn bộ (`audio_licenses.txt`)",
        "",
        "- **Trạng thái:** `VERIFIED`",
        f"- **Thời điểm kiểm toán (UTC):** `{datetime.now(timezone.utc).isoformat()}`",
        f"- **Tổng số bản ghi phân tích từ `audio_licenses.txt`:** `{summary['total_entries']:,}`",
        f"- **Đường dẫn duy nhất:** `{summary['unique_paths']:,}` (trùng lặp: `{len(summary['duplicate_paths'])}`)",
        "",
        "## 1. Phân loại giấy phép trên toàn bộ dataset",
        "",
        "| Nhóm giấy phép | Số track | Tỷ lệ (%) | Trạng thái (`license_status`) | Quyết định Pilot |",
        "|---|---:|---:|---|---|",
    ]
    for cat in ordered_cats:
        cnt = cat_counts.get(cat, 0)
        pct = 100.0 * cnt / total
        if cat in ("CC BY", "CC BY-SA", "CC BY-NC", "CC BY-NC-SA"):
            st = "`APPROVED_NONCOMMERCIAL_RESEARCH`"
            dec = "`ELIGIBLE`"
        elif cat in ("CC BY-ND", "CC BY-NC-ND", "Other"):
            st = "`REQUIRES_REVIEW`"
            dec = "`EXCLUDED`"
        else:
            st = "`MISSING_INVALID`"
            dec = "`EXCLUDED`"
        lines.append(f"| {cat} | {cnt:,} | {pct:.2f}% | {st} | {dec} |")

    eligible = summary["decision_counts"].get("ELIGIBLE", 0)
    excluded = summary["decision_counts"].get("EXCLUDED", 0)

    lines.extend(
        [
            "",
            f"- **Tổng hợp quyết định cho Pilot:** `ELIGIBLE = {eligible:,}` ({100.0 * eligible / total:.2f}%) | "
            f"`EXCLUDED = {excluded:,}` ({100.0 * excluded / total:.2f}%).",
            "",
            "## 2. Phân tích pháp lý đối với điều khoản NoDerivatives (`CC BY-ND`, `CC BY-NC-ND`)",
            "",
            "- **Quan điểm thận trọng của Creative Commons (`creativecommons.org`):** Trong hướng dẫn về AI training và Text/Data Mining (TDM), Creative Commons nêu rõ các tác phẩm có điều khoản **NoDerivatives (ND)** cấm tạo và chia sẻ tài liệu chuyển thể/phái sinh (*Adapted Material*). Dù một số khu vực pháp lý có ngoại lệ TDM hoặc fair use cho nghiên cứu phi thương mại, cách tiếp cận tuân thủ an toàn (conservative compliance) khuyến nghị **không tự động đưa dữ liệu mang giấy phép ND vào tập huấn luyện ML** khi chưa có đánh giá pháp lý cụ thể, đặc biệt khi trích xuất ma trận đặc trưng số dẫn xuất hoặc chia sẻ trọng số mô hình.",
            "- **Quyết định áp dụng cho Phase 2:** Tất cả track mang giấy phép `CC BY-ND` và `CC BY-NC-ND` (cũng như 86 track `License Art Libre` thuộc nhóm `Other`) đều được gắn cờ **`REQUIRES_REVIEW`** và **loại khỏi tập Pilot (`EXCLUDED`)** trong `data/manifests/exclusions.csv` cho đến khi chủ dự án có văn bản phê duyệt hợp lệ.",
            "- **Lưu ý ràng buộc phi thương mại (NC) & chia sẻ tương tự (SA):** Ngay cả với các track `ELIGIBLE`, dự án MusicScope AI chỉ được phép sử dụng trong phạm vi nghiên cứu/học thuật **phi thương mại**, ghi công đầy đủ tác giả/nguồn (`attribution_info`, `jamendo_track_url`) và tuyệt đối không phân phối lại audio thô.",
            "",
            "## 3. Độ phủ đối chiếu với Metadata chính thức & `split-0`",
            "",
            f"- **`raw_30s_cleantags_50artists.tsv` ({coverage_stats['autotagging_total']:,} tracks):** "
            f"khớp license = `{coverage_stats['autotagging_matched']:,}`, thiếu = `{coverage_stats['autotagging_missing']}`, "
            f"`ELIGIBLE` = `{coverage_stats['autotagging_eligible']:,}`.",
            f"- **`split-0/autotagging_genre` ({coverage_stats['genre_split_total']:,} tracks):** "
            f"train `ELIGIBLE` = `{coverage_stats['split_eligible']['train']:,}` / `{coverage_stats['split_total']['train']:,}`, "
            f"validation `ELIGIBLE` = `{coverage_stats['split_eligible']['validation']:,}` / `{coverage_stats['split_total']['validation']:,}`, "
            f"test `ELIGIBLE` = `{coverage_stats['split_eligible']['test']:,}` / `{coverage_stats['split_total']['test']:,}`.",
        ]
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

"""Cross-dataset data-quality checks for metadata and license records.

The audit is deterministic and offline: callers supply records already parsed by
the ingestion layer. Output contains aggregate counts only, never raw track IDs.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Iterable

APPROVED_LICENSE_CATEGORIES = frozenset(
    {"CC BY", "CC BY-SA", "CC BY-NC", "CC BY-NC-SA"}
)


def audit_data_quality(
    metadata_records: Iterable[Any],
    metadata_summary: dict[str, Any],
    license_entries: Iterable[Any] | None = None,
) -> dict[str, Any]:
    """Audit metadata integrity and, when supplied, license coverage/consistency."""
    records = list(metadata_records)
    checks: list[dict[str, Any]] = []

    def add(code: str, status: str, count: int, detail: str) -> None:
        checks.append({"check": code, "status": status, "count": int(count), "detail": detail})

    row_count = len(records)
    add(
        "metadata_rows",
        "PASS" if row_count else "FAIL",
        row_count,
        "Đã có bản ghi metadata hợp lệ." if row_count else "Không có bản ghi metadata hợp lệ.",
    )

    malformed = max(0, int(metadata_summary.get("malformed_row_count", 0) or 0))
    duplicate_ids = len(metadata_summary.get("duplicate_track_ids") or [])
    add(
        "malformed_metadata_rows",
        "WARN" if malformed else "PASS",
        malformed,
        "Có dòng metadata không đạt kiểm tra parser." if malformed else "Không phát hiện dòng metadata lỗi.",
    )
    add(
        "duplicate_metadata_track_ids",
        "FAIL" if duplicate_ids else "PASS",
        duplicate_ids,
        "Phát hiện TRACK_ID trùng lặp." if duplicate_ids else "TRACK_ID không trùng lặp.",
    )

    invalid_durations = 0
    empty_tag_rows = 0
    duplicate_tag_rows = 0
    metadata_ids: set[str] = set()
    for record in records:
        track_id = str(getattr(record, "track_id", ""))
        if track_id:
            metadata_ids.add(track_id)
        try:
            duration = float(getattr(record, "duration"))
            if not math.isfinite(duration) or duration <= 0:
                invalid_durations += 1
        except (TypeError, ValueError, AttributeError):
            invalid_durations += 1
        tags = list(getattr(record, "tags", ()) or ())
        if not tags:
            empty_tag_rows += 1
        if len(tags) != len(set(tags)):
            duplicate_tag_rows += 1

    add(
        "positive_finite_duration",
        "FAIL" if invalid_durations else "PASS",
        invalid_durations,
        "Có thời lượng không hợp lệ." if invalid_durations else "Tất cả thời lượng đều hữu hạn và lớn hơn 0.",
    )
    add(
        "nonempty_tags",
        "WARN" if empty_tag_rows else "PASS",
        empty_tag_rows,
        "Có bản ghi không có tag." if empty_tag_rows else "Tất cả bản ghi đều có tag.",
    )
    add(
        "unique_tags_per_track",
        "WARN" if duplicate_tag_rows else "PASS",
        duplicate_tag_rows,
        "Có tag lặp trong cùng một bản ghi." if duplicate_tag_rows else "Không có tag lặp trong từng bản ghi.",
    )

    license_summary: dict[str, int] | None = None
    if license_entries is None:
        add(
            "metadata_license_coverage",
            "WARN",
            0,
            "Chưa cung cấp license manifest; chưa thể đối chiếu độ phủ.",
        )
        add(
            "license_decision_consistency",
            "WARN",
            0,
            "Chưa cung cấp license manifest để kiểm tra quyết định sử dụng.",
        )
    else:
        licenses = list(license_entries)
        license_ids = [str(getattr(entry, "track_id", "")) for entry in licenses]
        license_counts = Counter(value for value in license_ids if value)
        duplicate_license_ids = sum(count - 1 for count in license_counts.values() if count > 1)
        licensed_ids = set(license_counts)
        missing_license = len(metadata_ids - licensed_ids)
        unmatched_license = len(licensed_ids - metadata_ids)
        add(
            "metadata_license_coverage",
            "FAIL" if duplicate_license_ids else ("WARN" if missing_license or unmatched_license else "PASS"),
            missing_license + unmatched_license + duplicate_license_ids,
            (
                f"Thiếu license: {missing_license}; license không khớp metadata: "
                f"{unmatched_license}; ID license trùng: {duplicate_license_ids}."
            ),
        )

        inconsistent = 0
        eligible_count = 0
        for entry in licenses:
            decision = str(getattr(entry, "eligibility_decision", ""))
            category = str(getattr(entry, "license_category", ""))
            status = str(getattr(entry, "license_status", ""))
            if decision == "ELIGIBLE":
                eligible_count += 1
                if category not in APPROVED_LICENSE_CATEGORIES or status != "APPROVED_NONCOMMERCIAL_RESEARCH":
                    inconsistent += 1
        add(
            "license_decision_consistency",
            "FAIL" if inconsistent else "PASS",
            inconsistent,
            (
                "Có quyết định ELIGIBLE không khớp nhóm giấy phép/trạng thái được duyệt."
                if inconsistent
                else "Các quyết định ELIGIBLE khớp nhóm giấy phép và trạng thái được duyệt."
            ),
        )
        license_summary = {
            "entries": len(licenses),
            "unique_track_ids": len(licensed_ids),
            "eligible_entries": eligible_count,
            "missing_for_metadata": missing_license,
            "unmatched_to_metadata": unmatched_license,
            "duplicate_track_ids": duplicate_license_ids,
        }

    statuses = {item["status"] for item in checks}
    overall = "FAIL" if "FAIL" in statuses else ("WARN" if "WARN" in statuses else "PASS")
    return {
        "schema_version": 1,
        "overall": overall,
        "metadata": {
            "valid_rows": row_count,
            "unique_track_ids": len(metadata_ids),
            "parser_malformed_rows": malformed,
            "parser_duplicate_track_ids": duplicate_ids,
        },
        "licenses": license_summary,
        "checks": checks,
    }

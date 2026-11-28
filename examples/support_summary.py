"""Read one saved report from stdin and print selected incident details."""

import json
import sys

from shirudo_python import MAX_REPORT_BYTES, MISSING, StatusFormatError, parse_status_report


def summarize(payload: bytes) -> dict[str, object]:
    report = parse_status_report(payload)
    row: dict[str, object] = {
        "status": report.summary.status,
        "reason": report.summary.reason,
        "alert_conditions": [c.type for c in report.conditions if c.status == "ALERT"],
        "loaded_upatches": [patch.name for patch in report.upatches_loaded],
        "tamper_total": None if report.tamper_attempts is None else report.tamper_attempts.total,
    }
    integrity = report.integrity_attempts
    if integrity is not MISSING:
        row["integrity_total"] = None if integrity is None else integrity.total
    return row


if __name__ == "__main__":
    try:
        print(json.dumps(summarize(sys.stdin.buffer.read(MAX_REPORT_BYTES + 1))))
    except (StatusFormatError, OSError):
        sys.exit("Could not read the status report or write the summary")

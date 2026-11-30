"""Two checks that matter when several programs share one venue.

1. Resource conflicts: one crew, room or vehicle booked twice at the same time.
2. Schedule discrepancies: the same act shown with different start times
   in different documents (printed poster, app, internal run sheet).
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime

STAMP = "%Y-%m-%d %H:%M"


def _minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def find_resource_conflicts(bookings: list[dict]) -> list[dict]:
    """bookings: resource, label, start, end as 'YYYY-MM-DD HH:MM'."""
    by_resource: dict[str, list[dict]] = defaultdict(list)
    for row in bookings:
        by_resource[row["resource"]].append(row)
    conflicts = []
    for resource, rows in by_resource.items():
        rows = sorted(rows, key=lambda r: r["start"])
        for i, a in enumerate(rows):
            for b in rows[i + 1:]:
                a_start = datetime.strptime(a["start"], STAMP)
                a_end = datetime.strptime(a["end"], STAMP)
                b_start = datetime.strptime(b["start"], STAMP)
                b_end = datetime.strptime(b["end"], STAMP)
                if a_start < b_end and b_start < a_end:
                    overlap = (min(a_end, b_end) - max(a_start, b_start)).seconds // 60
                    conflicts.append(
                        {
                            "resource": resource,
                            "first": a["label"],
                            "second": b["label"],
                            "overlap_minutes": overlap,
                        }
                    )
    return conflicts


def find_schedule_discrepancies(items: list[dict], sources: list[str]) -> dict:
    """items: day, act, source, start as 'HH:MM'. Compare across sources.

    Returns three lists: time mismatches, acts missing from a source,
    and start times outside a plausible event day.
    """
    grouped: dict[tuple, dict[str, str]] = defaultdict(dict)
    for row in items:
        grouped[(row["day"], row["act"])][row["source"]] = row["start"]

    mismatches, single_source, implausible = [], [], []
    for (day, act), seen in sorted(grouped.items()):
        if len(seen) < len(sources):
            missing = [s for s in sources if s not in seen]
            single_source.append(
                {"day": day, "act": act, "present_in": sorted(seen), "missing_from": missing}
            )
        times = set(seen.values())
        if len(times) > 1:
            minutes = [_minutes(t) for t in times]
            mismatches.append(
                {
                    "day": day,
                    "act": act,
                    "times": dict(sorted(seen.items())),
                    "gap_minutes": max(minutes) - min(minutes),
                }
            )
        for source, start in seen.items():
            hour = _minutes(start) // 60
            if hour < 7 or hour >= 22:
                implausible.append({"day": day, "act": act, "source": source, "start": start})
    return {
        "mismatches": mismatches,
        "single_source": single_source,
        "implausible": implausible,
    }

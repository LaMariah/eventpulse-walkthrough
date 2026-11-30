"""Transparent weighted risk score for one event.

This is a rules model, not a trained one. Weights are starting points.
Once real events are logged, fit them against what went wrong.
Every point of the score comes with a stated reason.
"""

from __future__ import annotations

WEIGHTS = {
    "block_pace": 25,
    "forecast_variance": 25,
    "unresolved_schedule_items": 15,
    "resource_conflicts": 15,
    "roles_without_backup": 10,
    "weak_vendors": 10,
}

PACE_FACTOR = {"protected": 0.0, "watch": 0.4, "act now": 1.0}


def _band(score: float) -> str:
    if score < 30:
        return "low"
    if score < 60:
        return "watch"
    return "high"


def score_event(
    pace_status: str,
    probability_of_fee: float,
    variance_pct: float,
    unresolved_schedule_items: int,
    resource_conflicts: int,
    roles_without_backup: int,
    critical_roles: int,
    weak_vendors: int,
    vendor_count: int,
) -> dict:
    factors = {
        "block_pace": max(PACE_FACTOR[pace_status], probability_of_fee),
        "forecast_variance": min(1.0, max(0.0, variance_pct) / 0.10),
        "unresolved_schedule_items": min(1.0, unresolved_schedule_items / 8),
        "resource_conflicts": min(1.0, resource_conflicts / 4),
        "roles_without_backup": roles_without_backup / critical_roles if critical_roles else 0.0,
        "weak_vendors": weak_vendors / vendor_count if vendor_count else 0.0,
    }
    reasons = {
        "block_pace": f"pace is '{pace_status}', chance of a fee is {probability_of_fee:.0%}",
        "forecast_variance": f"forecast is {variance_pct:+.1%} against line budgets",
        "unresolved_schedule_items": f"{unresolved_schedule_items} schedule items differ across documents",
        "resource_conflicts": f"{resource_conflicts} double bookings of crews or rooms",
        "roles_without_backup": f"{roles_without_backup} of {critical_roles} critical roles have no named backup",
        "weak_vendors": f"{weak_vendors} of {vendor_count} vendors score below the threshold",
    }
    components = []
    total = 0.0
    for key, weight in WEIGHTS.items():
        points = weight * factors[key]
        total += points
        components.append(
            {"factor": key, "weight": weight, "points": round(points, 1), "reason": reasons[key]}
        )
    return {"score": round(total, 1), "band": _band(total), "components": components}

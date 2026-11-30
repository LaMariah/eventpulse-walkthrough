"""Vendor scorecard built from past jobs.

The weights are visible on purpose. A planner who disagrees changes a number
and sees the ranking move. Nothing here is a trained model.
"""

from __future__ import annotations

from dataclasses import dataclass

WEIGHTS = {"on_time": 0.40, "price_discipline": 0.30, "incidents": 0.20, "response": 0.10}


@dataclass(frozen=True)
class Vendor:
    name: str
    category: str
    jobs: int
    on_time_rate: float
    invoice_variance: float
    incidents: int
    response_hours: float
    backup: bool


def score(vendor: Vendor) -> float:
    price = 1 - min(abs(vendor.invoice_variance) / 0.20, 1)
    incident_rate = vendor.incidents / vendor.jobs if vendor.jobs else 1.0
    incidents = 1 - min(incident_rate / 0.25, 1)
    response = 1 - min(vendor.response_hours / 48, 1)
    return 100 * (
        WEIGHTS["on_time"] * vendor.on_time_rate
        + WEIGHTS["price_discipline"] * price
        + WEIGHTS["incidents"] * incidents
        + WEIGHTS["response"] * response
    )


def scorecard(vendors: list[Vendor], weak_below: float = 70.0) -> list[dict]:
    rows = []
    for vendor in vendors:
        value = score(vendor)
        rows.append(
            {
                "name": vendor.name,
                "category": vendor.category,
                "score": round(value, 1),
                "weak": value < weak_below,
                "backup_named": vendor.backup,
            }
        )
    return sorted(rows, key=lambda r: r["score"], reverse=True)

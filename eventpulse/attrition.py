"""Room block attrition: exposure, simulation and pickup pace.

Simplification: every night of the block picks up at the same rate.
Real contracts differ by night, by reduction clause and by hotel resale terms.
Read the contract and set the parameters to match it before trusting a number.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date
from statistics import mean


@dataclass(frozen=True)
class RoomBlock:
    rooms_per_night: int
    nights: int
    rate: float
    allowance: float = 0.20
    resale_credit: float = 0.0

    @property
    def floor_rooms(self) -> float:
        """Rooms per night the group must pick up to avoid fees."""
        return self.rooms_per_night * (1 - self.allowance)


def exposure(block: RoomBlock, picked_up_per_night: float) -> float:
    """Fee owed for a given pickup, before any negotiated relief."""
    shortfall = max(0.0, block.floor_rooms - picked_up_per_night)
    return shortfall * block.nights * block.rate * (1 - block.resale_credit)


def simulate(
    block: RoomBlock,
    expected_pickup: float,
    spread: float,
    runs: int = 5000,
    seed: int = 7,
) -> dict:
    """Monte Carlo over final pickup share. Seeded so results repeat."""
    rng = random.Random(seed)
    fees = []
    for _ in range(runs):
        share = min(1.0, max(0.0, rng.gauss(expected_pickup, spread)))
        fees.append(exposure(block, share * block.rooms_per_night))
    fees.sort()
    return {
        "probability_of_fee": sum(1 for fee in fees if fee > 0) / runs,
        "expected_fee": mean(fees),
        "p90_fee": fees[int(runs * 0.9)],
        "runs": runs,
    }


def pickup_pace(
    block: RoomBlock,
    picked_up_per_night: float,
    today: date,
    cutoff: date,
) -> dict:
    """How far pickup sits from the contract floor, and how fast it must close."""
    days_left = (cutoff - today).days
    gap = max(0.0, block.floor_rooms - picked_up_per_night)
    weeks_left = max(days_left, 1) / 7
    if gap == 0:
        status = "protected"
    elif days_left <= 21:
        status = "act now"
    else:
        status = "watch"
    return {
        "days_to_cutoff": days_left,
        "floor_rooms": block.floor_rooms,
        "rooms_short_per_night": gap,
        "rooms_per_week_needed": gap / weeks_left,
        "status": status,
    }

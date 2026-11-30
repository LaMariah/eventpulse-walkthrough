"""Budget forecast that shows how firm each number is.

Every line carries a status. A signed contract moves little. A rough estimate
moves a lot. The simulation uses those spreads, so the forecast range reflects
how much of the budget still rests on estimates.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

# (low multiplier, high multiplier) around the likely value, by status.
# These spreads are starting assumptions. Replace them with history.
SPREAD = {
    "actual": (1.00, 1.00),
    "committed": (0.98, 1.03),
    "quoted": (0.95, 1.10),
    "estimate": (0.85, 1.30),
}


@dataclass(frozen=True)
class Line:
    category: str
    budget: float
    likely: float
    status: str
    source: str = "synthetic"
    note: str = ""

    @property
    def low(self) -> float:
        return self.likely * SPREAD[self.status][0]

    @property
    def high(self) -> float:
        return self.likely * SPREAD[self.status][1]

    @property
    def variance(self) -> float:
        return self.likely - self.budget


def totals(lines: list[Line], contingency: float = 0.0) -> dict:
    budget = sum(line.budget for line in lines)
    likely = sum(line.likely for line in lines)
    variance = likely - budget
    return {
        "line_budget": budget,
        "forecast": likely,
        "variance": variance,
        "variance_pct": variance / budget if budget else 0.0,
        "contingency": contingency,
        "contingency_left": contingency - max(0.0, variance),
        "ceiling": budget + contingency,
    }


def simulate(
    lines: list[Line],
    contingency: float = 0.0,
    runs: int = 5000,
    seed: int = 11,
) -> dict:
    rng = random.Random(seed)
    ceiling = sum(line.budget for line in lines) + contingency
    outcomes = []
    for _ in range(runs):
        total = 0.0
        for line in lines:
            if line.low == line.high:
                total += line.likely
            else:
                total += rng.triangular(line.low, line.high, line.likely)
        outcomes.append(total)
    outcomes.sort()
    return {
        "p10": outcomes[int(runs * 0.10)],
        "p50": outcomes[int(runs * 0.50)],
        "p90": outcomes[int(runs * 0.90)],
        "probability_over_ceiling": sum(1 for o in outcomes if o > ceiling) / runs,
        "runs": runs,
    }


def drivers(lines: list[Line], n: int = 3) -> list[Line]:
    """Lines that moved the most above budget."""
    return sorted(lines, key=lambda line: line.variance, reverse=True)[:n]


def confidence_mix(lines: list[Line]) -> dict:
    """Share of forecast spend by status. A high estimate share means a soft forecast."""
    total = sum(line.likely for line in lines) or 1.0
    mix = {status: 0.0 for status in SPREAD}
    for line in lines:
        mix[line.status] += line.likely / total
    return mix


def decision_memo(
    lines: list[Line],
    contingency: float,
    options: list[str],
    decision_date: str,
) -> str:
    """Four beats: what changed, driver, options, decision needed by."""
    t = totals(lines, contingency)
    top = drivers(lines, 1)[0]
    option_text = "\n".join(f"  {i}. {opt}" for i, opt in enumerate(options, 1))
    return (
        f"What changed: forecast {t['forecast']:,.0f} against line budgets of "
        f"{t['line_budget']:,.0f} ({t['variance_pct']:+.1%}).\n"
        f"Driver: {top.category}, {top.variance:+,.0f} versus budget ({top.status}).\n"
        f"Contingency left: {t['contingency_left']:,.0f} of {t['contingency']:,.0f}.\n"
        f"Options:\n{option_text}\n"
        f"Decision needed by: {decision_date}."
    )

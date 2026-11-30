"""Street operations cost model for Brazilian Day, Newark and Manhattan.

Source: data/street_ops_model.csv, exported from the planning workbook dated November 2026.
This is a planning model built from published city fees plus editable assumptions.
It is not a record of what any past event cost. Artist fees, stage, AV, travel,
media and marketing sit outside it.

The workbook labels each row with a basis. EventPulse maps those labels to how firm the number is:
  Published, Fee x assumption -> committed   (a public fee schedule)
  Estimate, Allowance         -> estimate    (an assumption, no quote yet)
  If billed, If applicable    -> excluded from base, shown as exposure
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eventpulse import forecast

STATUS = {
    "Published": "committed",
    "Fee × assumption": "committed",
    "Estimate": "estimate",
    "Allowance": "estimate",
}
CONTINGENCY = 0.15


def load(city: str) -> list[forecast.Line]:
    lines = []
    with open(ROOT / "data" / "street_ops_model.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["city"] != city or row["basis"] not in STATUS:
                continue
            amount = float(row["extended_usd"])
            lines.append(
                forecast.Line(row["item"], amount, amount, STATUS[row["basis"]], "planning model")
            )
    return lines


def report(city: str) -> None:
    lines = load(city)
    base = sum(l.likely for l in lines)
    contingency = base * CONTINGENCY
    sim = forecast.simulate(lines, contingency)
    mix = forecast.confidence_mix(lines)
    top = sorted(lines, key=lambda l: l.likely, reverse=True)[:3]

    print(f"\n{city.upper()}")
    print(f"  Organizer subtotal {base:,.0f}, contingency {contingency:,.0f}, planning total {base + contingency:,.0f}")
    print(f"  Firm (public fee schedule): {mix['committed']:.1%}   Resting on estimates: {mix['estimate']:.1%}")
    print(f"  Simulated range if estimates move: P10 {sim['p10']:,.0f}  P50 {sim['p50']:,.0f}  P90 {sim['p90']:,.0f}")
    print(f"  Chance spend exceeds subtotal plus 15% contingency: {sim['probability_over_ceiling']:.1%}")
    print("  Three largest lines:")
    for l in top:
        print(f"    {l.likely:>10,.0f}  {l.likely / base:>5.1%}  {l.category}")


def main() -> None:
    print("STREET OPERATIONS COST MODEL (planning model, November 2026)")
    for city in ("Newark", "Manhattan"):
        report(city)

    police_newark = next(l for l in load("Newark") if l.category.startswith("Municipal police"))
    base_newark = sum(l.likely for l in load("Newark"))
    print("\nWHAT-IF: WHO PAYS FOR POLICE")
    print(f"  Newark: police is {police_newark.likely:,.0f}, {police_newark.likely / base_newark:.1%} of the organizer subtotal.")
    print("  If the city absorbs it, the planning total falls by "
          f"{police_newark.likely * (1 + CONTINGENCY):,.0f} including contingency.")
    print("  Manhattan: base assumes no organizer charge. The workbook's what-if adds 140,000, "
          f"or {140000 * (1 + CONTINGENCY):,.0f} with contingency.")
    print("  One open question, who is billed, moves each city's total more than any other line.")


if __name__ == "__main__":
    main()

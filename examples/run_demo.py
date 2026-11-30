"""Runs every EventPulse module on one worked example and prints a weekly health report.

DATA LINEAGE
  recalled   : Gerusa confirmed it from her own records or memory
  estimated  : her best guess, to be replaced with records
  synthetic  : invented to exercise the code, not a claim about any real event

Only the schedule discrepancy comes from her own files.
The 180,000 total is a placeholder. The sponsor workbook it came from held wrong data.
Every split, rate, rooms count and vendor figure below is synthetic until she replaces it.
"""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eventpulse import attrition, conflicts, forecast, risk, vendors

TODAY = date(2019, 8, 12)   # synthetic "as of" date, about four weeks before show weekend
CUTOFF = date(2019, 8, 23)  # synthetic hotel cutoff

# ---------------------------------------------------------------- budget
LINES = [
    forecast.Line("Stage and production", 55000, 58500, "quoted", "synthetic"),
    forecast.Line("Talent and travel", 50000, 50000, "committed", "synthetic"),
    forecast.Line("Security and staffing", 22000, 23500, "estimate", "synthetic"),
    forecast.Line("Permits and city fees", 12000, 12000, "actual", "synthetic"),
    forecast.Line("Hospitality and lounge", 14000, 15500, "estimate", "synthetic"),
    forecast.Line("Marketing and signage", 12000, 11800, "quoted", "synthetic"),
]
TOTAL_BUDGET_PLACEHOLDER = 180000  # synthetic, not the real Newark budget
CONTINGENCY = TOTAL_BUDGET_PLACEHOLDER - sum(line.budget for line in LINES)

# ---------------------------------------------------------------- hotel block
BLOCK = attrition.RoomBlock(rooms_per_night=40, nights=3, rate=189.0, allowance=0.20)
PICKED_UP = 22  # synthetic rooms per night picked up so far

# ---------------------------------------------------------------- vendors
VENDORS = [
    vendors.Vendor("Stage and sound A", "production", 6, 0.95, 0.04, 0, 3, True),
    vendors.Vendor("Security B", "security", 4, 0.75, 0.12, 1, 20, False),
    vendors.Vendor("Staffing C", "staffing", 5, 0.90, 0.06, 0, 8, True),
    vendors.Vendor("Lounge furniture D", "hospitality", 3, 0.66, 0.15, 1, 30, False),
]

# ---------------------------------------------------------------- schedule
SOURCES = ["poster", "run_sheet"]
SCHEDULE = [
    {"day": "Sun", "act": "Kids show", "source": "poster", "start": "13:30"},
    {"day": "Sun", "act": "Kids show", "source": "run_sheet", "start": "14:30"},
    {"day": "Sun", "act": "Main stage open", "source": "poster", "start": "12:00"},
    {"day": "Sun", "act": "Main stage open", "source": "run_sheet", "start": "12:00"},
    {"day": "Sun", "act": "Closing set", "source": "run_sheet", "start": "18:00"},
]
BOOKINGS = [
    {"resource": "Stage crew 1", "label": "Sat teardown", "start": "2019-09-07 22:00", "end": "2019-09-07 23:30"},
    {"resource": "Stage crew 1", "label": "Sun load-in", "start": "2019-09-07 23:00", "end": "2019-09-08 02:00"},
    {"resource": "Lounge team", "label": "VIP setup", "start": "2019-09-08 09:00", "end": "2019-09-08 11:00"},
]
CRITICAL_ROLES = 6
ROLES_WITHOUT_BACKUP = 2


def money(x: float) -> str:
    return f"{x:,.0f}"


def main() -> None:
    t = forecast.totals(LINES, CONTINGENCY)
    sim = forecast.simulate(LINES, CONTINGENCY)
    mix = forecast.confidence_mix(LINES)

    pace = attrition.pickup_pace(BLOCK, PICKED_UP, TODAY, CUTOFF)
    block_sim = attrition.simulate(BLOCK, expected_pickup=0.55, spread=0.10)

    card = vendors.scorecard(VENDORS)
    weak = [row for row in card if row["weak"]]

    sched = conflicts.find_schedule_discrepancies(SCHEDULE, SOURCES)
    clashes = conflicts.find_resource_conflicts(BOOKINGS)

    result = risk.score_event(
        pace_status=pace["status"],
        probability_of_fee=block_sim["probability_of_fee"],
        variance_pct=t["variance_pct"],
        unresolved_schedule_items=len(sched["mismatches"]) + len(sched["single_source"]),
        resource_conflicts=len(clashes),
        roles_without_backup=ROLES_WITHOUT_BACKUP,
        critical_roles=CRITICAL_ROLES,
        weak_vendors=len(weak),
        vendor_count=len(VENDORS),
    )

    print("EVENTPULSE WEEKLY HEALTH REPORT (worked example, synthetic data)")
    print("=" * 64)
    print(f"Risk score: {result['score']} / 100  band: {result['band']}")
    for c in result["components"]:
        print(f"  {c['points']:>5}  of {c['weight']:<3} {c['factor']:<26} {c['reason']}")

    print("\nBUDGET")
    print(f"  Total budget (placeholder): {money(TOTAL_BUDGET_PLACEHOLDER)}")
    print(f"  Line budgets (synthetic): {money(t['line_budget'])}  contingency: {money(CONTINGENCY)}")
    print(f"  Forecast: {money(t['forecast'])}  variance: {t['variance_pct']:+.1%}")
    print(f"  P10 {money(sim['p10'])}  P50 {money(sim['p50'])}  P90 {money(sim['p90'])}")
    print(f"  Chance of exceeding ceiling: {sim['probability_over_ceiling']:.1%}")
    print("  Forecast resting on estimates: " + f"{mix['estimate']:.0%}")

    print("\nHOTEL BLOCK")
    print(f"  Floor {pace['floor_rooms']:.0f} rooms per night, picked up {PICKED_UP}, "
          f"{pace['rooms_short_per_night']:.0f} short, {pace['days_to_cutoff']} days to cutoff")
    print(f"  Rooms per week needed: {pace['rooms_per_week_needed']:.1f}  status: {pace['status']}")
    print(f"  Chance of fee: {block_sim['probability_of_fee']:.0%}  "
          f"expected {money(block_sim['expected_fee'])}  P90 {money(block_sim['p90_fee'])}")

    print("\nVENDORS")
    for row in card:
        flag = "WEAK" if row["weak"] else "ok"
        backup = "backup named" if row["backup_named"] else "NO BACKUP"
        print(f"  {row['score']:>5}  {row['name']:<22} {flag:<5} {backup}")

    print("\nSCHEDULE")
    for m in sched["mismatches"]:
        print(f"  MISMATCH {m['day']} {m['act']}: {m['times']} gap {m['gap_minutes']} min")
    for s in sched["single_source"]:
        print(f"  SINGLE SOURCE {s['day']} {s['act']}: missing from {s['missing_from']}")
    for c in clashes:
        print(f"  DOUBLE BOOKING {c['resource']}: {c['first']} vs {c['second']} ({c['overlap_minutes']} min)")

    print("\nDECISION MEMO")
    print(forecast.decision_memo(
        LINES, CONTINGENCY,
        ["Hold contingency and re-quote security", "Cut lounge scope", "Approve overage from sponsor funds"],
        "end of week",
    ))


if __name__ == "__main__":
    main()

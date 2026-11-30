import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eventpulse import attrition, conflicts, forecast, risk, vendors


def test_no_fee_when_pickup_meets_floor():
    block = attrition.RoomBlock(40, 3, 200.0, allowance=0.20)
    assert attrition.exposure(block, 32) == 0


def test_fee_math():
    block = attrition.RoomBlock(40, 3, 200.0, allowance=0.20)
    # floor 32, picked 22, short 10 rooms, 3 nights, 200 each
    assert attrition.exposure(block, 22) == 10 * 3 * 200


def test_simulation_is_repeatable():
    block = attrition.RoomBlock(40, 3, 200.0)
    a = attrition.simulate(block, 0.6, 0.1)
    b = attrition.simulate(block, 0.6, 0.1)
    assert a == b


def test_pace_status_act_now():
    block = attrition.RoomBlock(40, 3, 200.0)
    pace = attrition.pickup_pace(block, 20, date(2019, 8, 12), date(2019, 8, 20))
    assert pace["status"] == "act now"


def test_forecast_status_widens_range():
    firm = forecast.Line("a", 100, 100, "committed")
    soft = forecast.Line("b", 100, 100, "estimate")
    assert (soft.high - soft.low) > (firm.high - firm.low)


def test_schedule_mismatch_found():
    items = [
        {"day": "Sun", "act": "Kids show", "source": "poster", "start": "13:30"},
        {"day": "Sun", "act": "Kids show", "source": "run_sheet", "start": "14:30"},
    ]
    out = conflicts.find_schedule_discrepancies(items, ["poster", "run_sheet"])
    assert out["mismatches"][0]["gap_minutes"] == 60


def test_resource_overlap_found():
    rows = [
        {"resource": "crew", "label": "a", "start": "2019-09-07 22:00", "end": "2019-09-07 23:30"},
        {"resource": "crew", "label": "b", "start": "2019-09-07 23:00", "end": "2019-09-08 02:00"},
    ]
    assert conflicts.find_resource_conflicts(rows)[0]["overlap_minutes"] == 30


def test_back_to_back_is_not_a_conflict():
    rows = [
        {"resource": "crew", "label": "a", "start": "2019-09-07 20:00", "end": "2019-09-07 22:00"},
        {"resource": "crew", "label": "b", "start": "2019-09-07 22:00", "end": "2019-09-07 23:00"},
    ]
    assert conflicts.find_resource_conflicts(rows) == []


def test_vendor_ranking_orders_by_score():
    good = vendors.Vendor("g", "x", 5, 1.0, 0.0, 0, 1, True)
    bad = vendors.Vendor("b", "x", 5, 0.5, 0.2, 2, 48, False)
    assert vendors.scorecard([bad, good])[0]["name"] == "g"


def test_risk_bounds():
    low = risk.score_event("protected", 0, 0, 0, 0, 0, 6, 0, 4)
    high = risk.score_event("act now", 1, 0.2, 8, 4, 6, 6, 4, 4)
    assert low["score"] == 0
    assert high["score"] == 100

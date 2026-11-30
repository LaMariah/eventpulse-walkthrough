# EventPulse: an event operations walkthrough

Built by Gerusa Souza from her own events, for the Senior Manager, Meetings and Special Events interview at IAAPA.

![EventPulse weekly health report](docs/images/report.png)

The report above comes from `python3 examples/build_report.py`. Every figure in it is labeled synthetic or from her own files.

## The problem

Planners run several events at once across spreadsheets, email and chat. Four numbers decide whether a program holds: the budget forecast, the hotel block pickup, the vendor record and the schedule. They live in four places and no one sees them together until something fails.

Market evidence behind the problem (sources in `docs/iaapa_europe_briefing.md`):
- EventsAir State of Events 2026: 61.9% of 380+ professionals cite budget constraints, and 7% expect a significant budget increase.
- Global DMC Partners: rising costs rank first, then availability, budget management, timely approvals and contract negotiation.
- Cvent and Forrester guidance points to centralizing vendor and budget data.

## What is in this repo

| Module | Question it answers |
|---|---|
| `eventpulse/forecast.py` | Where will the budget land, and how firm is each line? |
| `eventpulse/attrition.py` | Will the room block trigger a fee, and how fast must pickup move? |
| `eventpulse/vendors.py` | Which vendors carry risk and have no backup? |
| `eventpulse/conflicts.py` | Do two documents disagree, and is any crew double booked? |
| `eventpulse/risk.py` | One score for the event, with a reason attached to every point. |

Run it:

```
python3 examples/run_demo.py
python3 examples/street_ops.py
python3 -m pytest tests
```

## Honest status

- The code runs and 10 tests pass.
- The risk score is a rules model with starting weights. It is not trained and not validated. The plan to validate it is in `docs/validation_plan.md`.
- Every number in the demo is tagged: `recalled` (Gerusa confirmed it), `estimated` (her best guess), `synthetic` (invented to run the code). Only the schedule discrepancy comes from her own files. Everything else is synthetic until she replaces it.
- No guest data, no personal data and no client contract terms are in this repo.

## Where the example comes from

Brazilian Day Newark, September 2019. The public poster lists the Sunday kids show at 1:30 p.m. The internal cue sheet shows a 2:15 set change and a 2:30 musical. EventPulse flags that gap as a 60 minute mismatch. The actual start time is unverified, so the walkthrough presents it as a catch the tool makes, not as a fact about what happened on the day.

## Docs

- `docs/report.html`: the visual report. Open it in a browser after cloning, or run `python3 examples/build_report.py`.
- `docs/street_ops_case.md`: street operations budget for Newark and Manhattan, sorted by how firm each number is.
- `docs/walkthrough.md`: the 12 minute interview path through resume and tool.
- `docs/iaapa_comparison.md`: what she did, what IAAPA does, where the gap sits and how to say it.
- `docs/iaapa_europe_briefing.md`: facts to know about IAAPA Europe before the call.
- `docs/data_needed.md`: what Gerusa still has to supply to replace synthetic data.
- `docs/validation_plan.md`: how to test the model against real events.

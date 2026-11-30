"""Builds docs/report.html from the same worked example that run_demo.py prints."""

import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "examples"))

import run_demo as d
from eventpulse import attrition, conflicts, forecast, risk, vendors


def build() -> str:
    t = forecast.totals(d.LINES, d.CONTINGENCY)
    sim = forecast.simulate(d.LINES, d.CONTINGENCY)
    mix = forecast.confidence_mix(d.LINES)
    pace = attrition.pickup_pace(d.BLOCK, d.PICKED_UP, d.TODAY, d.CUTOFF)
    bsim = attrition.simulate(d.BLOCK, 0.55, 0.10)
    card = vendors.scorecard(d.VENDORS)
    sched = conflicts.find_schedule_discrepancies(d.SCHEDULE, d.SOURCES)
    clashes = conflicts.find_resource_conflicts(d.BOOKINGS)
    weak = [r for r in card if r["weak"]]
    res = risk.score_event(
        pace["status"], bsim["probability_of_fee"], t["variance_pct"],
        len(sched["mismatches"]) + len(sched["single_source"]), len(clashes),
        d.ROLES_WITHOUT_BACKUP, d.CRITICAL_ROLES, len(weak), len(d.VENDORS),
    )

    drivers = "".join(
        f'<li><span class="pts">{c["points"]:g} / {c["weight"]}</span>'
        f'<span class="bar"><i style="width:{100 * c["points"] / c["weight"]:.0f}%"></i></span>'
        f'<span class="why"><b>{escape(c["factor"].replace("_", " "))}</b> {escape(c["reason"])}</span></li>'
        for c in res["components"]
    )
    lines = "".join(
        f'<tr><td>{escape(l.category)}</td><td class="n">{l.budget:,.0f}</td>'
        f'<td class="n">{l.likely:,.0f}</td><td class="n {"over" if l.variance > 0 else ""}">{l.variance:+,.0f}</td>'
        f'<td><span class="tag {l.status}">{l.status}</span></td></tr>'
        for l in d.LINES
    )
    vrows = "".join(
        f'<tr><td>{escape(r["name"])}</td><td class="n">{r["score"]}</td>'
        f'<td><span class="tag {"weak" if r["weak"] else "ok"}">{"below threshold" if r["weak"] else "ok"}</span></td>'
        f'<td>{"backup named" if r["backup_named"] else "no backup"}</td></tr>'
        for r in card
    )
    issues = "".join(
        f"<li><b>Mismatch</b> {escape(m['day'])} {escape(m['act'])}: poster {m['times']['poster']}, "
        f"run sheet {m['times']['run_sheet']} ({m['gap_minutes']} min)</li>"
        for m in sched["mismatches"]
    ) + "".join(
        f"<li><b>One source only</b> {escape(s['day'])} {escape(s['act'])}, missing from {escape(', '.join(s['missing_from']))}</li>"
        for s in sched["single_source"]
    ) + "".join(
        f"<li><b>Double booking</b> {escape(c['resource'])}: {escape(c['first'])} and {escape(c['second'])} overlap {c['overlap_minutes']} min</li>"
        for c in clashes
    )
    memo = forecast.decision_memo(
        d.LINES, d.CONTINGENCY,
        ["Hold contingency and re-quote security", "Cut lounge scope", "Approve overage from sponsor funds"],
        "end of week",
    )

    return f"""<title>EventPulse Report</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400;600&display=swap">
<style>
/* Layout: a one-page ops report. Score first, then four evidence panels, then the decision memo. */
:root {{ --bg:#f5f6f4; --surface:#ffffff; --fg:#1b2420; --muted:#5d6a63; --line:#d9dfdb; --accent:#0f6b5c;
  --warn:#b45309; --bad:#b42318; --good:#1f7a4d; --track:#e4e9e6;
  --sans:'IBM Plex Sans',system-ui,sans-serif; --mono:'IBM Plex Mono',ui-monospace,monospace; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#111816; --surface:#18211e; --fg:#e6ece8; --muted:#9aa9a1;
  --line:#2b3833; --accent:#4cc9ae; --warn:#f0a35a; --bad:#ff8a7a; --good:#6fd39c; --track:#26332e; color-scheme:dark }} }}
:root[data-theme="dark"] {{ --bg:#111816; --surface:#18211e; --fg:#e6ece8; --muted:#9aa9a1;
  --line:#2b3833; --accent:#4cc9ae; --warn:#f0a35a; --bad:#ff8a7a; --good:#6fd39c; --track:#26332e; color-scheme:dark }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.5 var(--sans); padding-block:24px;
  padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); }}
main {{ max-width:980px; margin:0 auto; display:grid; gap:20px; }}
h1 {{ font-size:1.7rem; margin:0; text-wrap:balance; }}
h2 {{ font-size:.8rem; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); margin:0 0 12px; }}
.sub {{ color:var(--muted); margin:4px 0 0; }}
.notice {{ border:1px solid var(--warn); color:var(--warn); padding:10px 12px; border-radius:6px; font-size:.9rem; }}
.hero {{ display:grid; grid-template-columns:200px 1fr; gap:24px; background:var(--surface); border:1px solid var(--line); border-radius:8px; padding:20px; }}
.score {{ font:600 3.4rem/1 var(--mono); color:var(--warn); }}
.score small {{ font-size:1rem; color:var(--muted); }}
.band {{ margin-top:8px; font-weight:600; text-transform:uppercase; letter-spacing:.06em; color:var(--warn); }}
ul.drivers {{ list-style:none; margin:0; padding:0; display:grid; gap:10px; min-width:0; }}
ul.drivers li {{ display:grid; grid-template-columns:70px 90px 1fr; gap:10px; align-items:center; }}
.pts {{ font:.85rem var(--mono); color:var(--muted); }}
.bar {{ height:8px; background:var(--track); border-radius:4px; overflow:hidden; }}
.bar i {{ display:block; height:100%; background:var(--accent); }}
.why {{ font-size:.9rem; min-width:0; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr)); gap:20px; }}
section.panel {{ background:var(--surface); border:1px solid var(--line); border-radius:8px; padding:18px; min-width:0; }}
.kv {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin-bottom:14px; }}
.kv div b {{ display:block; font:600 1.25rem var(--mono); }}
.kv div span {{ font-size:.8rem; color:var(--muted); }}
.scroll {{ overflow-x:auto; }}
table {{ border-collapse:collapse; width:100%; font-size:.9rem; }}
th {{ text-align:left; font-weight:600; color:var(--muted); border-bottom:1px solid var(--line); padding:6px 8px; }}
td {{ border-bottom:1px solid var(--line); padding:6px 8px; }}
td.n, th.n {{ text-align:right; font-family:var(--mono); font-variant-numeric:tabular-nums; }}
td.over {{ color:var(--bad); }}
.tag {{ font:.75rem var(--mono); padding:2px 6px; border-radius:4px; border:1px solid var(--line); }}
.tag.estimate,.tag.weak {{ color:var(--bad); border-color:var(--bad); }}
.tag.quoted {{ color:var(--warn); border-color:var(--warn); }}
.tag.committed,.tag.actual,.tag.ok {{ color:var(--good); border-color:var(--good); }}
ul.issues {{ margin:0; padding-left:18px; display:grid; gap:6px; }}
pre {{ margin:0; font:.85rem/1.6 var(--mono); white-space:pre-wrap; }}
footer {{ color:var(--muted); font-size:.85rem; }}
@media (max-width:640px) {{ .hero {{ grid-template-columns:1fr; }} ul.drivers li {{ grid-template-columns:60px 1fr; }} ul.drivers .bar {{ display:none; }} .kv {{ grid-template-columns:1fr 1fr; }} }}
</style>
<main>
  <header>
    <h1>EventPulse weekly health report</h1>
    <p class="sub">Worked example on Brazilian Day Newark, as of 12 Aug 2019. Built by Gerusa Souza.</p>
  </header>
  <p class="notice">Data lineage: only the poster versus run sheet gap comes from Gerusa's own files. The 180,000 total is a placeholder, because the sponsor workbook it came from held wrong data. Every other figure is synthetic and stands in until she replaces it. The risk model uses starting weights and is not validated.</p>

  <div class="hero">
    <div><div class="score">{res['score']}<small> / 100</small></div><div class="band">{res['band']}</div></div>
    <ul class="drivers">{drivers}</ul>
  </div>

  <div class="grid">
    <section class="panel">
      <h2>Budget forecast</h2>
      <div class="kv">
        <div><b>{t['forecast']:,.0f}</b><span>forecast</span></div>
        <div><b>{t['variance_pct']:+.1%}</b><span>vs line budgets</span></div>
        <div><b>{sim['probability_over_ceiling']:.1%}</b><span>chance over ceiling</span></div>
      </div>
      <p class="sub">Range across 5,000 runs: {sim['p10']:,.0f} (P10), {sim['p50']:,.0f} (P50), {sim['p90']:,.0f} (P90). {mix['estimate']:.0%} of the forecast rests on estimates.</p>
      <div class="scroll"><table><tr><th>Line</th><th class="n">Budget</th><th class="n">Forecast</th><th class="n">Variance</th><th>Status</th></tr>{lines}</table></div>
    </section>

    <section class="panel">
      <h2>Hotel room block</h2>
      <div class="kv">
        <div><b>{d.PICKED_UP} / {pace['floor_rooms']:.0f}</b><span>rooms per night vs floor</span></div>
        <div><b>{pace['days_to_cutoff']}</b><span>days to cutoff</span></div>
        <div><b>{pace['rooms_per_week_needed']:.1f}</b><span>rooms per week needed</span></div>
      </div>
      <p class="sub">Status: <b>{pace['status']}</b>. Chance of an attrition fee: {bsim['probability_of_fee']:.0%}. Expected fee {bsim['expected_fee']:,.0f}, worst 10 percent of runs {bsim['p90_fee']:,.0f}.</p>
    </section>

    <section class="panel">
      <h2>Vendor scorecard</h2>
      <div class="scroll"><table><tr><th>Vendor</th><th class="n">Score</th><th>Flag</th><th>Backup</th></tr>{vrows}</table></div>
    </section>

    <section class="panel">
      <h2>Schedule and crew checks</h2>
      <ul class="issues">{issues}</ul>
    </section>
  </div>

  <section class="panel"><h2>Decision memo</h2><pre>{escape(memo)}</pre></section>
  <footer>Source code: github.com/LaMariah/eventpulse-walkthrough. Regenerate with examples/build_report.py.</footer>
</main>
"""


if __name__ == "__main__":
    out = ROOT / "docs" / "report.html"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")

# Case: street operations budget for Brazilian Day

Source: `data/street_ops_model.csv`, exported from a planning workbook dated November 2026 (Newark, three days, and Manhattan, one day). Run it with `python3 examples/street_ops.py`.

## What the workbook is

A planning model built from published city fee schedules plus editable assumptions for staffing and rates. Each row carries a basis: Published, Fee times assumption, Estimate, Allowance, If applicable or Illustration. It excludes artist fees, stage and AV, travel, media and marketing. Its own notes say staffing and rates are assumptions, not quotes, and that historical payments need original invoices.

EventPulse reads those basis labels as confidence levels. That makes the soft spots visible.

## What EventPulse finds

| | Newark | Manhattan |
|---|---|---|
| Organizer subtotal | 321,200 | 339,715 |
| Planning total with 15% contingency | 369,380 | 390,672 |
| Share on a public fee schedule | 0.3% | 5.5% |
| Share resting on estimates or allowances | 99.7% | 94.5% |
| Largest line | Police and traffic officers, 138,600 (43.2%) | Private security, 89,100 (26.2%) |

The finding: the biggest cost question in each city is who pays, not how much a unit costs. Newark police is 43.2% of the subtotal. Manhattan assumes no organizer charge for police, and the workbook's own what-if adds 140,000. Confirming chargeability in writing moves either total by about 160,000, more than any vendor negotiation.

Checks run on the workbook: the Newark subtotal (321,200) and Manhattan subtotal (339,715) match the sum of their rows, and the 15% contingency and both illustrative totals reconcile.

## How to use it in the interview

"Before I negotiate anything, I sort the budget by how firm each number is. In my street operations model, over 94% of the spend in both cities is an assumption. The first job is to turn the largest assumption, who is billed for police, into a written answer from the city."

## Open items

1. This is a 2026 planning model. It does not describe what the 2019 Newark production cost. Present it as a planning method, not as a past budget.
2. The 180,000 dollar figure in the portfolio and this model's 369,380 dollar Newark total cover different scope. The model leaves out artist, stage and AV costs and includes city operations. State which scope the 180,000 covers before an interviewer asks.
3. Who built the workbook, and which rates came from real quotes? Say so up front.

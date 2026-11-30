# How to validate EventPulse

Status today: unvalidated. The score and spreads are starting assumptions.

1. Backtest on her own past events. For each event, log the four inputs at eight, four and two weeks out, then record what went wrong. Target: 5 events.
2. Compare the score to outcomes. Did the high bands precede real problems? Adjust weights by hand first.
3. Replace the forecast spreads with actual invoice versus quote history, by category.
4. Test with two other planners. Ask which output they would act on and which they ignore.
5. Only after 20+ logged events, consider a fitted model such as logistic regression. Keep the reasons list.

Claim to make in the interview: "Rules model with visible weights, backtest plan defined, validation not complete."

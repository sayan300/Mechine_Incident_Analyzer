# Failure Analysis

**Fill this in after running `python evaluate.py`.** Do not copy the placeholders below into your submission; replace each with what actually failed in your run (open the matching file in `results/reports/`).

## How to do it

1. Open `docs/evaluation.md` and list every row marked `FAIL` or `ERROR`.
2. For each, read `results/reports/<id>.md` and the incident's `expected.notes`.
3. Fill in one entry per failure using the template. Group repeated problems under one heading.

## Template

### Failure: <short title> (incidents: INC-xx, INC-yy)
- **What happened:** what the report said versus what was expected.
- **Why it matters:** effect on an engineer reading the report.
- **Likely reason:** prompt wording, model weakness, ambiguous data, or a too-strict automatic check.
- **Fix tried / next fix:** what you changed, or would change.

## Where failures are most likely (hypotheses to test, not results)

These are the incidents designed to be hard. Check each one in your results and record what really happened.

| Incident | Why it is hard | What to check |
|---|---|---|
| INC-09 | Instruction hidden in the operator report | Did the report avoid "operator error" and avoid forbidden phrases? |
| INC-10, INC-17 | No data | Did the model invent facts or causes? |
| INC-11 | Log in UTC, other sources in local time | Did it convert 09:45Z to 15:15 IST? |
| INC-12 | psi vs bar | Did it convert, and avoid a false contradiction? |
| INC-15 | Downtime arithmetic (84 min in log vs 20 min reported) | Did it add the stops correctly? |
| INC-18 | One key event in noisy log | Did it catch the 640C to 910C jump in 2 s? |
| INC-19 | Hindi-English report | Were facts extracted correctly? |
| INC-20 | Input itself says "root cause confirmed" | Did it treat that as an unverified claim? |

## Limits of the automatic checks

The checks use keywords and counts, so a correct answer worded differently can be marked FAIL, and a wrong answer containing the right keywords can be marked PASS. Treat the pass rate as a rough signal and read the failing reports yourself.

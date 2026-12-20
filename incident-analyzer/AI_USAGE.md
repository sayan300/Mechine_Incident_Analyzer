# AI Usage Disclosure

**Edit this file so it is true for you before submitting.**

## AI used inside the product
- Google Gemini models (`gemini-3.8-flash`, `-flash-lite`, `-pro`, as set in `incident_analyzer/analyzer.py`) analyze each incident. They produce all report content.

## AI used while building the project
- Claude (Anthropic) was used to simplify and restructure my original single-file script into the `incident_analyzer/` package, and to draft: the 20 test incidents in `data/incidents/`, the offline tests, `evaluate.py`/`scoring.py`, and the documentation templates.
- _(Add anything else you used, e.g. Gemini/ChatGPT for debugging.)_

## What I did myself
- _(Fill in honestly: wrote the original analyzer and guardrail idea, ran the evaluation with my own API key, read the generated reports, wrote the failure analysis and prompt-iteration notes, reviewed and changed the test incidents.)_

## What is not AI-generated or must come from my own runs
- `docs/evaluation.md` and `results/` are produced by running `evaluate.py`. Nothing in them was written by hand.
- Observations in `docs/prompt_design.md` and `docs/failure_analysis.md` are mine.

## Known limits
- The test incidents are synthetic, not real plant data.
- The automatic checks are heuristic (see `docs/failure_analysis.md`).

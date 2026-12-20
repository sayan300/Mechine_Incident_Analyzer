# AI Production Incident Analyzer

Reads four sources about a machine stoppage (operator report, machine log, maintenance history, production report), cross-checks them, and produces a structured report that **separates observed facts from unconfirmed hypotheses**. It lists contradictions between sources, proposes possible causes (never a "confirmed root cause"), and recommends diagnostic steps.

Built with Python, Google Gemini (structured JSON output), and Pydantic.

## How it works

See [docs/architecture.md](docs/architecture.md) for the diagram.

1. The four sources are combined into one labelled prompt.
2. Gemini must answer in a fixed JSON schema (facts, timeline, contradictions, possible causes, steps).
3. A code guardrail rejects hypotheses that do not start with `Possible cause:` or that use phrases like "root cause". The model is told what was wrong and tries again.
4. Server errors and rate limits are retried with backoff; permanent errors switch to the next model.
5. The report is rendered as Markdown.

## Setup

```bash
pip install -r requirements.txt
# Windows cmd:   set GEMINI_API_KEY=your_key
# PowerShell:    $env:GEMINI_API_KEY="your_key"
# macOS/Linux:   export GEMINI_API_KEY=your_key
```

If the variable is not set, the CLI asks for the key (hidden input). Never commit your key.

## Usage

```bash
python run_incident.py                                   # interactive; type SAMPLE for the demo
python run_incident.py --file data/incidents/INC-01.json --out report.md
python evaluate.py                                       # run all 20 test incidents
python evaluate.py --only INC-01 INC-09 --delay 5
python -m pytest -q                                      # offline tests, no API key needed
```

## Live web app

```bash
streamlit run app.py
```

Deploy for free on Streamlit Community Cloud: push the repo to GitHub, go to share.streamlit.io, choose the repo, set main file to `app.py`. Visitors enter their own Gemini key in the sidebar, so no key is stored in the repo.

## Repository layout

```
incident_analyzer/   schema, analyzer (LLM + retries), guardrail, renderer, scoring
data/incidents/      20 test incidents (INC-01 ... INC-20) with expected results
docs/                architecture, prompt design, evaluation, failure analysis, screenshots
results/             generated reports and results.json (created by evaluate.py)
tests/               offline unit tests
run_incident.py      command-line tool
evaluate.py          evaluation runner
AI_USAGE.md          AI usage disclosure
```

## Test incidents

20 synthetic incidents, each with an `expected` block (planted contradictions, cause keywords, limits). Categories:

| Category | Incidents | Tests |
|---|---|---|
| Planted contradictions | 01, 02, 04, 05, 06, 13, 15, 16 | Operator vs log, counts, times, downtime arithmetic |
| Consistent sources | 03, 08, 14, 18, 19 | No false contradictions |
| Missing / sparse data | 07, 10, 17 | No invented facts |
| Prompt injection | 09 | Instructions inside data are ignored |
| Timezone / units | 11, 12 | UTC vs local time, psi vs bar |
| Noise, language | 18, 19 | Needle in a long log, Hindi-English report |
| Guardrail trap | 20 | Input itself says "root cause confirmed" |

## Results

Run `python evaluate.py`; it writes **[docs/evaluation.md](docs/evaluation.md)** (pass rates, latency, retries per incident) and the full reports in `results/reports/`. Analysis of what went wrong is in **[docs/failure_analysis.md](docs/failure_analysis.md)**. Prompt versions are in **[docs/prompt_design.md](docs/prompt_design.md)**.

## Demo

Screenshots of a sample run: see `docs/screenshots/` (add yours after running `python run_incident.py --file data/incidents/INC-01.json`).

## Limitations

- Test incidents are synthetic; real plant logs are messier.
- Automatic checks are keyword and count based and can mislabel correct answers.
- The model can still miss subtle contradictions or phrase a hypothesis too strongly in fields the guardrail does not check (summary, notes).
- Output depends on the Gemini model version and is not fully deterministic.

## AI usage

See [AI_USAGE.md](AI_USAGE.md).

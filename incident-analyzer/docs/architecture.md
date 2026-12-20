# Architecture

```mermaid
flowchart TD
    A[Operator Report] --> E
    B[Machine Log] --> E
    C[Maintenance History] --> E
    D[Production Report] --> E
    E[build_input: labelled sections] --> F[Gemini model<br/>system prompt + JSON schema, temp 0.1]
    F --> G{Valid JSON<br/>matching schema?}
    G -- no --> H[Retry same model, up to 3 attempts]
    H --> F
    G -- yes --> I{Epistemic guardrail<br/>check_report}
    I -- violation --> J[Append rejection reason to prompt]
    J --> F
    I -- pass --> K[IncidentAnalysisReport]
    F -. 429 / 5xx .-> L[Exponential backoff]
    L --> F
    F -. bad key, model not found, timeout .-> M[Fall back to next model<br/>flash, flash-lite, pro]
    M --> F
    K --> N[render_markdown]
    N --> O[Report: facts, timeline, contradictions,<br/>possible causes, investigation steps]
    K --> P[scoring.py + evaluate.py<br/>20 test incidents]
```

## Components

| File | Role |
|---|---|
| `incident_analyzer/schema.py` | Pydantic models; the LLM must return JSON in this shape |
| `incident_analyzer/analyzer.py` | System prompt, API call, retries, model fallback |
| `incident_analyzer/guardrail.py` | Rejects hypotheses that sound like confirmed causes |
| `incident_analyzer/render.py` | JSON report to Markdown |
| `incident_analyzer/scoring.py` | Automatic checks against each incident's `expected` block |
| `evaluate.py` | Runs all incidents, writes `results/` and `docs/evaluation.md` |
| `run_incident.py` | Command-line tool (interactive or `--file`) |

## Design decisions

- **Structured output.** A schema forces separate fields for facts, timeline, contradictions and causes, so facts cannot blur into hypotheses.
- **Guardrail in code, not just in the prompt.** A prompt rule can be ignored by the model, so the same rule is enforced after generation and the model is asked to correct itself.
- **Failure handling by error type.** Temporary errors are retried, permanent ones switch model, so a bad key does not waste 9 calls.
- **Low temperature (0.1).** Incident analysis should be repeatable, not creative.

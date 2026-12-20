"""Turn a report into readable Markdown."""
from .schema import IncidentAnalysisReport


def render_markdown(r: IncidentAnalysisReport) -> str:
    out = [f"# Incident Analysis Report - {r.machine_id}",
           f"\n**Incident Summary:** {r.incident_summary}\n"]

    out.append("### Symptoms")
    out += [f"- {s}" for s in r.symptoms]

    out.append("\n### Observed Facts")
    out += [f"- {f.fact} **[{f.source}]**" for f in r.observed_facts]

    out.append("\n### Reconstructed Timeline")
    out += [f"- **{t.timestamp_or_order}**: {t.event} *({t.source})*" for t in r.timeline]

    out.append("\n### Relevant Maintenance History")
    out += [f"- {m}" for m in r.relevant_maintenance_history] or ["- None recorded"]

    out.append("\n### Cross-Source Contradictions & Discrepancies")
    out += [f"- **{c.topic}**: {c.source_a_claim} **VS.** {c.source_b_claim} - *{c.analytical_note}*"
            for c in r.cross_source_contradictions] or ["- No contradictions detected across sources."]

    out.append("\n### Possible Causes (Hypotheses - Unconfirmed)")
    for i, pc in enumerate(r.possible_causes, 1):
        out.append(f"{i}. **{pc.hypothesis}** *(Confidence: {pc.confidence})*")
        out.append(f"   - *Supporting Evidence:* {', '.join(pc.supporting_facts)}")
        out.append(f"   - *Why Unconfirmed:* {pc.why_unconfirmed}")

    out.append("\n### Recommended Investigation Steps")
    out += [f"- **[{s.priority}]** {s.action} *(Tests: {s.target_hypothesis})*"
            for s in r.recommended_investigation]

    return "\n".join(out)

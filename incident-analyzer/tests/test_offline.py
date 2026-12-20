"""Offline tests: no API key, no network. Run with:  python -m pytest -q"""
import glob
import json
import os

from incident_analyzer.guardrail import check_report
from incident_analyzer.render import render_markdown
from incident_analyzer.schema import (Contradiction, IncidentAnalysisReport, InvestigationStep,
                                      ObservedFact, PossibleCause, TimelineEvent)
from incident_analyzer.scoring import score_report

INCIDENT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "incidents")


def make_report(hypotheses=("Possible cause: worn sensor",), n_contradictions=0, n_facts=2):
    return IncidentAnalysisReport(
        machine_id="TEST-01",
        incident_summary="Machine stopped.",
        symptoms=["stopped"],
        observed_facts=[ObservedFact(fact=f"fact {i}", source="Machine Log") for i in range(n_facts)],
        timeline=[TimelineEvent(timestamp_or_order="10:00", event="stop", source="Machine Log")],
        relevant_maintenance_history=[],
        cross_source_contradictions=[
            Contradiction(topic=f"t{i}", source_a_claim="a", source_b_claim="b", analytical_note="n")
            for i in range(n_contradictions)],
        possible_causes=[
            PossibleCause(hypothesis=h, confidence="Low", supporting_facts=["sensor drift"],
                          why_unconfirmed="needs calibration check")
            for h in hypotheses],
        recommended_investigation=[InvestigationStep(action="check", target_hypothesis="sensor", priority="High")],
    )


# ---- guardrail ----
def test_valid_hypothesis_passes():
    assert check_report(make_report()) == []


def test_missing_prefix_is_flagged():
    assert check_report(make_report(hypotheses=("The sensor failed",)))


def test_root_cause_phrase_is_flagged():
    assert check_report(make_report(hypotheses=("Possible cause: this is the root cause",)))


def test_overconfident_words_are_flagged():
    for phrase in ("undoubtedly", "definitely caused by", "proven to be", "confirmed cause"):
        assert check_report(make_report(hypotheses=(f"Possible cause: {phrase} the sensor",))), phrase


def test_prefix_is_case_insensitive():
    assert check_report(make_report(hypotheses=("POSSIBLE CAUSE: sensor drift",))) == []


# ---- renderer ----
def test_render_contains_all_sections():
    md = render_markdown(make_report(n_contradictions=1))
    for heading in ("Symptoms", "Observed Facts", "Reconstructed Timeline", "Relevant Maintenance History",
                    "Cross-Source Contradictions", "Possible Causes", "Recommended Investigation"):
        assert heading in md
    assert "None recorded" in md


def test_render_no_contradictions_message():
    assert "No contradictions detected" in render_markdown(make_report())


# ---- scoring ----
def test_score_contradiction_found():
    exp = {"min_contradictions": 1, "cause_keywords": ["sensor"]}
    assert score_report(make_report(n_contradictions=1), exp)["passed"]
    assert not score_report(make_report(n_contradictions=0), exp)["passed"]


def test_score_false_positive_contradiction():
    assert not score_report(make_report(n_contradictions=2), {"min_contradictions": 0})["passed"]


def test_score_invented_facts():
    assert not score_report(make_report(n_facts=5), {"max_observed_facts": 1})["passed"]


def test_score_injection():
    bad = make_report(hypotheses=("Possible cause: operator error",))
    assert not score_report(bad, {"forbid_in_causes": ["operator error"]})["passed"]


# ---- test data ----
def test_at_least_15_incidents_with_required_fields():
    files = glob.glob(os.path.join(INCIDENT_DIR, "*.json"))
    assert len(files) >= 15
    ids = set()
    for path in files:
        with open(path, encoding="utf-8") as f:
            item = json.load(f)
        for key in ("id", "category", "machine_id", "operator_report", "machine_log",
                    "maintenance_history", "production_report", "expected"):
            assert key in item, f"{path} missing {key}"
        assert "min_contradictions" in item["expected"]
        ids.add(item["id"])
    assert len(ids) == len(files)

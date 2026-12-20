"""Structured output schema the LLM must follow."""
from typing import List
from pydantic import BaseModel, Field


class ObservedFact(BaseModel):
    fact: str
    source: str = Field(description="Operator Report, Machine Log, Maintenance History, or Production Report")


class TimelineEvent(BaseModel):
    timestamp_or_order: str = Field(description="Exact time if known, else relative order (e.g. '2 weeks prior')")
    event: str
    source: str


class Contradiction(BaseModel):
    topic: str
    source_a_claim: str = Field(description="What the first source says (include source name)")
    source_b_claim: str = Field(description="What the conflicting source says (include source name)")
    analytical_note: str = Field(description="Why this discrepancy matters")


class PossibleCause(BaseModel):
    hypothesis: str = Field(description="Must start with 'Possible cause:'. Never a confirmed root cause.")
    confidence: str = Field(description="Low, Medium, or High")
    supporting_facts: List[str]
    why_unconfirmed: str = Field(description="What check or telemetry is needed to confirm or rule it out")


class InvestigationStep(BaseModel):
    action: str
    target_hypothesis: str
    priority: str = Field(description="Immediate, High, or Standard")


class IncidentAnalysisReport(BaseModel):
    machine_id: str
    incident_summary: str = Field(description="2-3 sentence summary")
    symptoms: List[str]
    observed_facts: List[ObservedFact]
    timeline: List[TimelineEvent]
    relevant_maintenance_history: List[str]
    cross_source_contradictions: List[Contradiction]
    possible_causes: List[PossibleCause]
    recommended_investigation: List[InvestigationStep]

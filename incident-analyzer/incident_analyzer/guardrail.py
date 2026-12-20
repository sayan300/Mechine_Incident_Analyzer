"""Epistemic guardrail: hypotheses must never be presented as confirmed causes."""
import re
from typing import List

from .schema import IncidentAnalysisReport

FORBIDDEN_PATTERNS = [
    r"\broot cause\b",
    r"\bconfirmed cause\b",
    r"\bdefinitely caused by\b",
    r"\bproven to be\b",
    r"\bundoubtedly\b",
]
REQUIRED_PREFIX = "possible cause:"


class GuardrailViolation(Exception):
    pass


def check_report(report: IncidentAnalysisReport) -> List[str]:
    """Return a list of rule violations (empty list = report is OK)."""
    problems = []
    for i, cause in enumerate(report.possible_causes, 1):
        text = cause.hypothesis.lower().strip()
        if not text.startswith(REQUIRED_PREFIX):
            problems.append(f"Cause #{i} must start with 'Possible cause:'")
        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, text):
                problems.append(f"Cause #{i} contains forbidden phrase '{pattern}'")
    return problems

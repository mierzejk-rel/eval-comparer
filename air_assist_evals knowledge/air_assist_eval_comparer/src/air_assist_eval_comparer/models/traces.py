"""Trace-level models for individual evaluation records and scorer feedback."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CriterionResult:
    """Single expectation result parsed from a RubricV2 feedback rationale."""

    name: str
    state: str
    material: bool
    rationale: str


@dataclass(frozen=True)
class TraceFeedback:
    """Single scorer feedback attached to a trace."""

    scorer_name: str
    value: float | str | None
    rationale: str | None
    source_type: str | None
    source_id: str | None
    metadata: dict[str, Any] | None
    error: str | None
    criteria: tuple[CriterionResult, ...]


@dataclass(frozen=True)
class TraceRecord:
    """Complete record for a single invocation trace with all assessments."""

    trace_id: str
    use_cases: tuple[str, ...]
    dataset_id: str | None
    execution_duration_ms: int | None
    ordinal_grade: str | None
    feedbacks: tuple[TraceFeedback, ...]

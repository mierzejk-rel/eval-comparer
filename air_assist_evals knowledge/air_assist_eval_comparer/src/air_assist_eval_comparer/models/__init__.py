"""Data model classes for evaluation run comparison."""

from air_assist_eval_comparer.models.derived import (
    DerivedMetrics,
    ErrorModeOccurrence,
    GradeCount,
    UseCaseBreakdown,
)
from air_assist_eval_comparer.models.identity import (
    KNOWN_PARAM_KEYS,
    RunIdentity,
    RunParams,
)
from air_assist_eval_comparer.models.metrics import (
    ExecutionTimeMetrics,
    PassRateMetrics,
    RunMetrics,
    ScorerAggregate,
    TokenUsageMetrics,
)
from air_assist_eval_comparer.models.run_data import EvalRunData
from air_assist_eval_comparer.models.tables import RubricEntry
from air_assist_eval_comparer.models.traces import (
    CriterionResult,
    TraceFeedback,
    TraceRecord,
)

__all__ = [
    "CriterionResult",
    "DerivedMetrics",
    "ErrorModeOccurrence",
    "EvalRunData",
    "ExecutionTimeMetrics",
    "GradeCount",
    "KNOWN_PARAM_KEYS",
    "PassRateMetrics",
    "RubricEntry",
    "RunIdentity",
    "RunMetrics",
    "RunParams",
    "ScorerAggregate",
    "TokenUsageMetrics",
    "TraceFeedback",
    "TraceRecord",
    "UseCaseBreakdown",
]

"""Top-level container for a single evaluation run."""

from dataclasses import dataclass

from air_assist_eval_comparer.models.derived import DerivedMetrics
from air_assist_eval_comparer.models.identity import RunIdentity, RunParams
from air_assist_eval_comparer.models.metrics import RunMetrics
from air_assist_eval_comparer.models.tables import RubricEntry
from air_assist_eval_comparer.models.traces import TraceRecord


@dataclass(frozen=True)
class EvalRunData:
    """Complete snapshot of a single Air Assist evaluation run from MLflow."""

    run_id: str
    experiment_id: str
    experiment_name: str
    identity: RunIdentity
    params: RunParams
    metrics: RunMetrics
    traces: tuple[TraceRecord, ...]
    rubric_entries: tuple[RubricEntry, ...]
    derived: DerivedMetrics

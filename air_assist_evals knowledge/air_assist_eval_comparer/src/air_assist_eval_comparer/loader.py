"""MLflow data extraction and run loading orchestration."""

import json
import logging
import re
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import mlflow
from mlflow.entities import Trace

from r1_evals.config import setup_mlflow
from r1_evals.normalization import normalize_use_cases
from r1_evals.reporting.rubric_dashboard_v2 import _parse_criteria_from_rationale

from air_assist_eval_comparer.models import (
    CriterionResult,
    DerivedMetrics,
    ErrorModeOccurrence,
    EvalRunData,
    ExecutionTimeMetrics,
    GradeCount,
    KNOWN_PARAM_KEYS,
    PassRateMetrics,
    RubricEntry,
    RunIdentity,
    RunMetrics,
    RunParams,
    ScorerAggregate,
    TokenUsageMetrics,
    TraceFeedback,
    TraceRecord,
    UseCaseBreakdown,
)

logger = logging.getLogger(__name__)

STEP_CONNECT = "Connecting"
STEP_PARAMS = "Params & tags"
STEP_METRICS = "Metrics"
STEP_TRACES = "Traces"
STEP_RUBRICS = "Rubrics"
STEP_DERIVED = "Derived"
STEP_DONE = "Done"

LOAD_STEPS = (STEP_CONNECT, STEP_PARAMS, STEP_METRICS, STEP_TRACES, STEP_RUBRICS, STEP_DERIVED, STEP_DONE)

ProgressCallback = Callable[[str, str], None]

_PASS_AT_RE = re.compile(r"^pass@(\d+)$")
_PASS_POWER_RE = re.compile(r"^pass\^(\d+)$")
_SCORER_AVG_UC_RE = re.compile(r"^(.+)_avg_(.+)$")
_SCORER_AVG_RE = re.compile(r"^(.+)_avg$")

_NON_SCORER_PREFIXES = (
    "execution_time",
    "avg_prompt",
    "avg_completion",
    "avg_total",
    "avg_reasoning",
    "avg_cached",
    "avg_llm",
    "total_llm",
    "total_pass_rate",
    "pass@",
    "pass^",
    "max_k",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "reasoning_tokens",
    "cached_tokens",
    "llm_calls",
    "eval.",
)

_ORDINAL_GRADES = frozenset({"Good", "Acceptable", "Partial", "Poor", "Critical Error"})

_RUBRIC_SCORER_NAMES = frozenset({"RubricV2", "Rubric"})


def _noop_progress(_step: str, _detail: str) -> None:
    pass


def _safe_int(val: Any) -> int | None:
    """Coerce to int or return None."""
    if val is None:
        return None
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return None


def _safe_float(val: Any) -> float | None:
    """Coerce to float or return None."""
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def _ts_to_utc(ms: int | None) -> datetime | None:
    """Convert millisecond epoch timestamp to UTC datetime."""
    if ms is None or ms == 0:
        return None
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)


def _is_feedback_error_truthy(value: float | str | None) -> bool:
    """Check whether an errors_* feedback value indicates an error was detected."""
    if isinstance(value, str):
        return value.lower() == "true"
    if isinstance(value, (int, float)):
        return value >= 1.0
    return bool(value) if value is not None else False


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def load_run(
    run_id: str,
    experiment_id: str | None = None,
    *,
    on_progress: ProgressCallback = _noop_progress,
) -> EvalRunData:
    """Load all data for a single evaluation run from MLflow."""
    on_progress(STEP_CONNECT, "Setting up MLflow connection...")
    setup_mlflow()
    client = mlflow.MlflowClient()
    on_progress(STEP_CONNECT, "Connected")

    on_progress(STEP_PARAMS, f"Fetching run {run_id[:8]}...")
    run = client.get_run(run_id)

    if experiment_id is None:
        experiment_id = run.info.experiment_id

    experiment = client.get_experiment(experiment_id)
    experiment_name = experiment.name if experiment else experiment_id

    params = dict(run.data.params) if run.data.params else {}
    tags = dict(run.data.tags) if run.data.tags else {}

    identity = _build_identity(run, tags)
    run_params = _build_params(params)
    on_progress(STEP_PARAMS, f"{len(params)} params, {len(tags)} tags")

    on_progress(STEP_METRICS, "Parsing metrics...")
    raw_metrics = dict(run.data.metrics) if run.data.metrics else {}
    metrics = _build_metrics(raw_metrics)
    on_progress(STEP_METRICS, f"{len(raw_metrics)} metrics, {len(metrics.scorer_aggregates)} scorers")

    on_progress(STEP_TRACES, "Searching traces...")
    raw_traces: list[Trace] = mlflow.search_traces(
        locations=[experiment_id],
        run_id=run_id,
        return_type="list",
    )
    if not isinstance(raw_traces, list):
        raw_traces = []
    on_progress(STEP_TRACES, f"Processing {len(raw_traces)} traces...")
    traces = _build_traces(raw_traces)
    on_progress(STEP_TRACES, f"{len(traces)} trace records built")

    on_progress(STEP_RUBRICS, "Downloading rubrics.json...")
    rubric_entries = _load_rubrics_table(client, run_id)
    on_progress(STEP_RUBRICS, f"{len(rubric_entries)} rubric entries")

    on_progress(STEP_DERIVED, "Computing grade distributions...")
    derived = _compute_derived(traces)
    on_progress(
        STEP_DERIVED,
        f"{derived.overall_grades.total} grades, {len(derived.per_use_case)} use cases",
    )

    on_progress(STEP_DONE, "Complete")

    return EvalRunData(
        run_id=run_id,
        experiment_id=experiment_id,
        experiment_name=experiment_name,
        identity=identity,
        params=run_params,
        metrics=metrics,
        traces=traces,
        rubric_entries=rubric_entries,
        derived=derived,
    )


# ---------------------------------------------------------------------------
# Identity & params
# ---------------------------------------------------------------------------


def _build_identity(run: Any, tags: dict[str, str]) -> RunIdentity:
    """Extract git provenance, timing, and scorer model from run info and tags."""
    info = run.info
    return RunIdentity(
        git_commit=tags.get("mlflow.source.git.commit"),
        git_branch=tags.get("mlflow.source.git.branch"),
        git_repo_url=tags.get("mlflow.source.git.repoURL"),
        source_type=tags.get("mlflow.source.type"),
        scorer_model=tags.get("eval.scorer_model"),
        start_time_utc=_ts_to_utc(info.start_time),
        end_time_utc=_ts_to_utc(info.end_time),
        status=info.status or "UNKNOWN",
        lifecycle_stage=info.lifecycle_stage or "active",
    )


def _build_params(params: dict[str, str]) -> RunParams:
    """Map flat MLflow params dict to typed RunParams."""
    return RunParams(
        runner_class=params.get("runner_class"),
        runner_name=params.get("runner_name"),
        config_version=params.get("config_version"),
        eval_set=params.get("eval_set"),
        rubrics_count=_safe_int(params.get("rubrics_count")),
        n_repetitions=_safe_int(params.get("n_repetitions")),
        max_rubrics=_safe_int(params.get("max_rubrics")),
        n_variants=_safe_int(params.get("n_variants")),
        dataset=params.get("dataset"),
        model=params.get("model"),
        temperature=params.get("temperature"),
        top_p=params.get("top_p"),
        model_version=params.get("model_version"),
        workspace_id=params.get("workspace_id"),
        subset_id=params.get("subset_id"),
        response_format=params.get("response_format"),
        config_metadata_version=params.get("config_metadata_version"),
        required_tools=params.get("required_tools"),
        extra={k: v for k, v in params.items() if k not in KNOWN_PARAM_KEYS},
    )


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def _build_metrics(raw: dict[str, float]) -> RunMetrics:
    """Parse raw MLflow metrics dict into structured RunMetrics."""
    exec_time = ExecutionTimeMetrics(
        p50_s=_safe_float(raw.get("execution_time_p50_s")),
        p90_s=_safe_float(raw.get("execution_time_p90_s")),
        p95_s=_safe_float(raw.get("execution_time_p95_s")),
    )

    token_usage = TokenUsageMetrics(
        avg_prompt_tokens=_safe_int(raw.get("avg_prompt_tokens")),
        avg_completion_tokens=_safe_int(raw.get("avg_completion_tokens")),
        avg_total_tokens=_safe_int(raw.get("avg_total_tokens")),
        avg_reasoning_tokens=_safe_int(raw.get("avg_reasoning_tokens")),
        avg_cached_tokens=_safe_int(raw.get("avg_cached_tokens")),
        avg_llm_calls_per_trace=_safe_int(raw.get("avg_llm_calls_per_trace")),
        total_llm_calls=_safe_int(raw.get("total_llm_calls")),
    )

    pass_at_k: dict[int, float] = {}
    pass_power_k: dict[int, float] = {}
    for key, val in raw.items():
        m = _PASS_AT_RE.match(key)
        if m:
            pass_at_k[int(m.group(1))] = val
            continue
        m = _PASS_POWER_RE.match(key)
        if m:
            pass_power_k[int(m.group(1))] = val

    pass_rate = PassRateMetrics(
        total_pass_rate=_safe_float(raw.get("total_pass_rate")),
        max_k=_safe_int(raw.get("max_k")),
        pass_at_k=pass_at_k,
        pass_power_k=pass_power_k,
    )

    scorer_overall: dict[str, float] = {}
    scorer_by_uc: dict[str, dict[str, float]] = {}

    for key, val in raw.items():
        if any(key.startswith(p) for p in _NON_SCORER_PREFIXES):
            continue
        m = _SCORER_AVG_UC_RE.match(key)
        if m:
            scorer_name = m.group(1)
            use_case = m.group(2)
            scorer_by_uc.setdefault(scorer_name, {})[use_case] = val
            continue
        m = _SCORER_AVG_RE.match(key)
        if m:
            scorer_overall[m.group(1)] = val

    all_scorer_names = sorted(set(scorer_overall) | set(scorer_by_uc))
    scorer_aggregates = tuple(
        ScorerAggregate(
            scorer_name=name,
            overall_avg=scorer_overall.get(name, 0.0),
            per_use_case=scorer_by_uc.get(name, {}),
        )
        for name in all_scorer_names
    )

    return RunMetrics(
        execution_time=exec_time,
        token_usage=token_usage,
        pass_rate=pass_rate,
        scorer_aggregates=scorer_aggregates,
        raw=raw,
    )


# ---------------------------------------------------------------------------
# Traces
# ---------------------------------------------------------------------------


def _extract_span_attributes(trace: Trace) -> tuple[str | None, str | None]:
    """Extract use_case and dataset_id from root span attributes."""
    try:
        spans = trace.data.spans if trace.data else []
        if spans:
            root = spans[0]
            attrs = getattr(root, "attributes", {}) or {}
            return attrs.get("use_case"), attrs.get("dataset_id")
    except Exception:
        pass
    return None, None


def _build_single_feedback(assessment: Any, scorer_name: str) -> TraceFeedback:
    """Convert one MLflow assessment into a TraceFeedback."""
    fb = assessment.feedback
    rationale = getattr(assessment, "rationale", None)
    if not rationale and fb:
        rationale = getattr(fb, "rationale", None) or ""

    metadata = getattr(assessment, "metadata", None)
    if metadata is not None and not isinstance(metadata, dict):
        metadata = None

    criteria: tuple[CriterionResult, ...] = ()
    if scorer_name in _RUBRIC_SCORER_NAMES and rationale:
        parsed = _parse_criteria_from_rationale(rationale)
        criteria = tuple(
            CriterionResult(
                name=c.name,
                state=c.state,
                material=c.material,
                rationale=c.rationale,
            )
            for c in parsed
        )

    return TraceFeedback(
        scorer_name=scorer_name,
        value=fb.value if fb else None,
        rationale=rationale,
        source_type=str(fb.source.source_type) if fb and getattr(fb, "source", None) else None,
        source_id=fb.source.source_id if fb and getattr(fb, "source", None) else None,
        metadata=metadata,
        error=getattr(fb, "error", None) if fb else None,
        criteria=criteria,
    )


def _resolve_use_cases(
    assessments: list[Any],
    span_use_case: str | None,
) -> tuple[str, ...]:
    """Determine use cases from RubricV2 metadata, falling back to span attributes."""
    for assessment in assessments:
        name = getattr(assessment, "name", "")
        if name not in _RUBRIC_SCORER_NAMES:
            continue
        metadata = getattr(assessment, "metadata", None)
        if not isinstance(metadata, dict):
            continue
        uc_raw = metadata.get("use_case")
        if isinstance(uc_raw, list):
            return tuple(str(u) for u in uc_raw if u)
        if uc_raw is not None:
            return tuple(normalize_use_cases(str(uc_raw)))
    if span_use_case:
        return (span_use_case,)
    return ()


def _build_traces(raw_traces: list[Trace]) -> tuple[TraceRecord, ...]:
    """Convert MLflow traces into TraceRecord frozen dataclasses."""
    records: list[TraceRecord] = []
    for trace in raw_traces:
        span_use_case, dataset_id = _extract_span_attributes(trace)

        feedbacks: list[TraceFeedback] = []
        ordinal_grade: str | None = None
        assessments = trace.info.assessments or []

        for assessment in assessments:
            scorer_name = getattr(assessment, "name", "")

            if scorer_name == "ordinal_grade":
                fb = assessment.feedback
                raw_grade = fb.value if fb else None
                ordinal_grade = str(raw_grade) if raw_grade is not None else None
                continue

            feedbacks.append(_build_single_feedback(assessment, scorer_name))

        use_cases = _resolve_use_cases(assessments, span_use_case)

        records.append(
            TraceRecord(
                trace_id=trace.info.trace_id,
                use_cases=use_cases,
                dataset_id=dataset_id,
                execution_duration_ms=trace.info.execution_duration,
                ordinal_grade=ordinal_grade,
                feedbacks=tuple(feedbacks),
            )
        )

    return tuple(records)


# ---------------------------------------------------------------------------
# Rubrics table
# ---------------------------------------------------------------------------


def _load_rubrics_table(client: Any, run_id: str) -> tuple[RubricEntry, ...]:
    """Download and parse the rubrics.json table artifact."""
    entries: list[RubricEntry] = []
    try:
        artifacts = client.list_artifacts(run_id)
        if not any(a.path == "rubrics.json" for a in artifacts):
            return ()

        with tempfile.TemporaryDirectory() as tmpdir:
            local_path = client.download_artifacts(run_id, "rubrics.json", tmpdir)
            full_path = Path(local_path)
            if full_path.is_dir():
                candidates = [f for f in full_path.iterdir() if f.suffix == ".json"]
                if candidates:
                    full_path = candidates[0]

            data = json.loads(full_path.read_text(encoding="utf-8"))

        rows = data if isinstance(data, list) else data.get("data", data.get("rows", []))
        for row in rows:
            if not isinstance(row, dict):
                continue
            raw_inputs = row.get("inputs", [])
            if isinstance(raw_inputs, str):
                raw_inputs = [raw_inputs]
            entries.append(
                RubricEntry(
                    name=row.get("name"),
                    dataset=row.get("dataset"),
                    use_case=row.get("use_case"),
                    inputs=tuple(raw_inputs),
                    input_variant_count=row.get("# input variants", len(raw_inputs)),
                    author=row.get("author"),
                    full_path=row.get("full_path"),
                )
            )
    except Exception as exc:
        logger.warning("Could not load rubrics.json table: %s", exc)

    return tuple(entries)


# ---------------------------------------------------------------------------
# Derived metrics
# ---------------------------------------------------------------------------


def _compute_derived(traces: tuple[TraceRecord, ...]) -> DerivedMetrics:
    """Compute grade distributions, use-case breakdowns, and error mode aggregations."""
    grade_counts: dict[str, int] = {g: 0 for g in _ORDINAL_GRADES}
    uc_grades: dict[str, dict[str, int]] = defaultdict(lambda: {g: 0 for g in _ORDINAL_GRADES})
    uc_trace_ids: dict[str, list[str]] = defaultdict(list)
    error_modes_map: dict[str, list[str]] = defaultdict(list)

    for trace in traces:
        grade = trace.ordinal_grade
        if grade in grade_counts:
            grade_counts[grade] += 1

        for uc in trace.use_cases:
            if grade in uc_grades[uc]:
                uc_grades[uc][grade] += 1
            uc_trace_ids[uc].append(trace.trace_id)

        for fb in trace.feedbacks:
            if fb.scorer_name in _RUBRIC_SCORER_NAMES and fb.metadata:
                for em in fb.metadata.get("detected_error_modes", []):
                    if isinstance(em, dict) and em.get("detected"):
                        error_modes_map[em.get("name", "unknown")].append(trace.trace_id)
            if fb.scorer_name.startswith("errors_") and _is_feedback_error_truthy(fb.value):
                error_modes_map[fb.scorer_name].append(trace.trace_id)

    total = sum(grade_counts.values())
    overall = GradeCount(
        good=grade_counts["Good"],
        acceptable=grade_counts["Acceptable"],
        partial=grade_counts["Partial"],
        poor=grade_counts["Poor"],
        critical_error=grade_counts["Critical Error"],
        total=total,
    )

    breakdowns: list[UseCaseBreakdown] = []
    for uc in sorted(uc_grades):
        gc = uc_grades[uc]
        uc_total = sum(gc.values())
        breakdowns.append(
            UseCaseBreakdown(
                use_case=uc,
                display_name=uc.replace("_", " ").title(),
                grades=GradeCount(
                    good=gc["Good"],
                    acceptable=gc["Acceptable"],
                    partial=gc["Partial"],
                    poor=gc["Poor"],
                    critical_error=gc["Critical Error"],
                    total=uc_total,
                ),
                trace_ids=tuple(uc_trace_ids[uc]),
            )
        )

    error_modes = tuple(
        ErrorModeOccurrence(
            name=em_name,
            count=len(tids),
            affected_trace_ids=tuple(tids),
        )
        for em_name, tids in sorted(error_modes_map.items(), key=lambda x: -len(x[1]))
    )

    return DerivedMetrics(
        overall_grades=overall,
        per_use_case=tuple(breakdowns),
        error_modes=error_modes,
    )

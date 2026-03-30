"""Inspect and structure all MLflow data from an r1_evals evaluation run.

Fetches run params, tags, metrics, traces, assessments, artifacts, and
dataset inputs, then organises them into typed dataclasses that mirror the
r1_evals evaluation pipeline stages.

Usage::

    python analyses/run_inspector/inspect_run.py --run-id 4f6043b4d41d417992e3cddbd780e98c

    # Save snapshot for later comparison
    python analyses/run_inspector/inspect_run.py \\
        --run-id 4f6043b4d41d417992e3cddbd780e98c \\
        --output snapshot.pkl
"""

from __future__ import annotations

import argparse
import json
import logging
import pickle
import re
import sys
import textwrap
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import mlflow
from mlflow.entities import Trace

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Known r1_evals scorer names (from air_assist_v2.toml and common configs)
# ---------------------------------------------------------------------------
QUALITY_SCORER_NAMES = frozenset({
    "source_fidelity",
    "answer_completeness",
    "entity_completeness",
    "citation_attribution",
    "citation_format_valid",
    "citation_completeness",
})


# ===================================================================
# Data structures — all picklable (dataclasses + builtins only)
# ===================================================================

@dataclass
class RunIdentity:
    """Git provenance (agent project) and run timing."""

    git_commit: str | None = None
    git_branch: str | None = None
    git_repo_url: str | None = None
    source_type: str | None = None
    start_time_ms: int = 0
    end_time_ms: int | None = None
    status: str = "UNKNOWN"
    lifecycle_stage: str = "active"


@dataclass
class RunConfig:
    """Run parameters from _log_run_params() and log_tags() paths."""

    runner_class: str | None = None
    runner_name: str | None = None
    config_version: str | None = None
    eval_set: str | None = None
    rubrics_count: int | None = None
    n_repetitions: int | None = None
    max_rubrics: int | None = None
    n_variants: int | None = None
    dataset: str | None = None
    eval_agent: str | None = None
    eval_eval_set: str | None = None
    eval_dataset: str | None = None
    eval_model_name: str | None = None
    eval_config_version: str | None = None
    eval_rubrics_count: int | None = None
    eval_sample_size: int | None = None
    eval_threshold: float | None = None
    runner_params: dict[str, str] = field(default_factory=dict)


@dataclass
class EvalContext:
    """Eval context tags from log_tags() and evaluate_run_async()."""

    scorer_model: str | None = None
    repo: str | None = None
    team: str | None = None
    source: str | None = None
    branch: str | None = None
    git_sha: str | None = None
    dirty: str | None = None
    run_type: str | None = None
    triggered_by_user: str | None = None
    environment: str | None = None
    pr_number: str | None = None


@dataclass
class RubricEntry:
    """Row from the rubrics.json table artifact."""

    name: str | None = None
    dataset: str | None = None
    use_case: str | None = None
    inputs: list[str] = field(default_factory=list)
    input_variant_count: int = 0
    author: str | None = None
    full_path: str | None = None


@dataclass
class FeedbackSnapshot:
    """Single scorer feedback on a trace."""

    scorer_name: str = ""
    value: float | str | None = None
    rationale: str | None = None
    metadata: dict | None = None
    source_type: str | None = None
    source_id: str | None = None
    error: str | None = None


@dataclass
class TraceSnapshot:
    """Single trace with assessments grouped by r1_evals scorer category."""

    trace_id: str = ""
    request_id: str = ""
    inputs: dict | None = None
    outputs: dict | None = None
    use_case: str | None = None
    dataset_id: str | None = None
    execution_duration_ms: int | None = None
    rubric_feedback: FeedbackSnapshot | None = None
    ordinal_grade: str | None = None
    quality_feedbacks: list[FeedbackSnapshot] = field(default_factory=list)
    error_mode_feedbacks: list[FeedbackSnapshot] = field(default_factory=list)
    other_feedbacks: list[FeedbackSnapshot] = field(default_factory=list)


@dataclass
class ScorerAverage:
    """Aggregate averages for one scorer, overall and per use case."""

    scorer_name: str = ""
    overall_avg: float = 0.0
    per_use_case: dict[str, float] = field(default_factory=dict)


@dataclass
class ExecutionTimeMetrics:
    p50_s: float | None = None
    p90_s: float | None = None
    p95_s: float | None = None


@dataclass
class TokenUsageMetrics:
    avg_prompt_tokens: int | None = None
    avg_completion_tokens: int | None = None
    avg_total_tokens: int | None = None
    avg_reasoning_tokens: int | None = None
    avg_cached_tokens: int | None = None
    avg_llm_calls_per_trace: int | None = None
    total_llm_calls: int | None = None


@dataclass
class PassRateMetrics:
    max_k: int | None = None
    pass_at: dict[int, float] = field(default_factory=dict)
    pass_power: dict[int, float] = field(default_factory=dict)


@dataclass
class ThresholdMetrics:
    eval_pass: float | None = None
    eval_good_pct: float | None = None


@dataclass
class MetricsSnapshot:
    """All metrics semantically grouped per the audit report."""

    scorer_averages: list[ScorerAverage] = field(default_factory=list)
    execution_time: ExecutionTimeMetrics = field(default_factory=ExecutionTimeMetrics)
    token_usage: TokenUsageMetrics = field(default_factory=TokenUsageMetrics)
    pass_rate: PassRateMetrics = field(default_factory=PassRateMetrics)
    threshold: ThresholdMetrics = field(default_factory=ThresholdMetrics)
    raw_metrics: dict[str, float] = field(default_factory=dict)


@dataclass
class ArtifactInfo:
    path: str = ""
    file_size: int | None = None
    is_dir: bool = False


@dataclass
class DatasetInputInfo:
    name: str | None = None
    digest: str | None = None
    source_type: str | None = None


@dataclass
class EvalRunSnapshot:
    """Complete snapshot of an r1_evals evaluation run from MLflow."""

    run_id: str = ""
    experiment_id: str = ""
    experiment_name: str = ""
    experiment_description: str | None = None
    identity: RunIdentity = field(default_factory=RunIdentity)
    config: RunConfig = field(default_factory=RunConfig)
    eval_context: EvalContext = field(default_factory=EvalContext)
    rubrics: list[RubricEntry] = field(default_factory=list)
    traces: list[TraceSnapshot] = field(default_factory=list)
    metrics: MetricsSnapshot = field(default_factory=MetricsSnapshot)
    artifacts: list[ArtifactInfo] = field(default_factory=list)
    dataset_inputs: list[DatasetInputInfo] = field(default_factory=list)


# ===================================================================
# Parsing helpers
# ===================================================================

_KNOWN_PARAMS = {
    "runner_class", "runner_name", "config_version", "eval_set",
    "rubrics_count", "n_repetitions", "max_rubrics", "n_variants", "dataset",
    "eval.agent", "eval.eval_set", "eval.dataset", "eval.model_name",
    "eval.config_version", "eval.rubrics_count", "eval.sample_size",
    "eval.threshold",
}

_EVAL_TAG_MAP = {
    "eval.scorer_model": "scorer_model",
    "eval.repo": "repo",
    "eval.team": "team",
    "eval.source": "source",
    "eval.branch": "branch",
    "eval.git_sha": "git_sha",
    "eval.dirty": "dirty",
    "eval.run_type": "run_type",
    "eval.triggered_by_user": "triggered_by_user",
    "eval.environment": "environment",
    "eval.pr_number": "pr_number",
}

_PASS_AT_RE = re.compile(r"^pass@(\d+)$")
_PASS_POWER_RE = re.compile(r"^pass\^(\d+)$")
_SCORER_AVG_UC_RE = re.compile(r"^(.+)_avg_(.+)$")
_SCORER_AVG_RE = re.compile(r"^(.+)_avg$")


def _safe_int(val: Any) -> int | None:
    if val is None:
        return None
    try:
        return int(val)
    except (ValueError, TypeError):
        return None


def _safe_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def _parse_json(raw: str | None) -> dict | None:
    if raw is None:
        return None
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {"_value": parsed}
    except (json.JSONDecodeError, TypeError):
        return None


# ===================================================================
# Fetching and building
# ===================================================================

def _build_identity(run: Any) -> RunIdentity:
    tags = run.data.tags or {}
    info = run.info
    return RunIdentity(
        git_commit=tags.get("mlflow.source.git.commit"),
        git_branch=tags.get("mlflow.source.git.branch"),
        git_repo_url=tags.get("mlflow.source.git.repoURL"),
        source_type=tags.get("mlflow.source.type"),
        start_time_ms=info.start_time or 0,
        end_time_ms=info.end_time,
        status=info.status or "UNKNOWN",
        lifecycle_stage=info.lifecycle_stage or "active",
    )


def _build_config(params: dict[str, str]) -> RunConfig:
    cfg = RunConfig(
        runner_class=params.get("runner_class"),
        runner_name=params.get("runner_name"),
        config_version=params.get("config_version"),
        eval_set=params.get("eval_set"),
        rubrics_count=_safe_int(params.get("rubrics_count")),
        n_repetitions=_safe_int(params.get("n_repetitions")),
        max_rubrics=_safe_int(params.get("max_rubrics")),
        n_variants=_safe_int(params.get("n_variants")),
        dataset=params.get("dataset"),
        eval_agent=params.get("eval.agent"),
        eval_eval_set=params.get("eval.eval_set"),
        eval_dataset=params.get("eval.dataset"),
        eval_model_name=params.get("eval.model_name"),
        eval_config_version=params.get("eval.config_version"),
        eval_rubrics_count=_safe_int(params.get("eval.rubrics_count")),
        eval_sample_size=_safe_int(params.get("eval.sample_size")),
        eval_threshold=_safe_float(params.get("eval.threshold")),
    )
    cfg.runner_params = {
        k: v for k, v in params.items() if k not in _KNOWN_PARAMS
    }
    return cfg


def _build_eval_context(tags: dict[str, str]) -> EvalContext:
    ctx = EvalContext()
    for tag_key, attr_name in _EVAL_TAG_MAP.items():
        val = tags.get(tag_key)
        if val is not None:
            setattr(ctx, attr_name, val)
    return ctx


def _build_rubrics_from_table(client: Any, run_id: str) -> list[RubricEntry]:
    """Try to download rubrics.json table artifact and parse it."""
    import tempfile
    import os

    entries: list[RubricEntry] = []
    try:
        artifacts = client.list_artifacts(run_id)
        rubric_artifacts = [a for a in artifacts if a.path == "rubrics.json"]
        if not rubric_artifacts:
            return entries

        with tempfile.TemporaryDirectory() as tmpdir:
            local_path = client.download_artifacts(run_id, "rubrics.json", tmpdir)
            full_path = os.path.join(tmpdir, "rubrics.json") if local_path == tmpdir else local_path
            if os.path.isdir(full_path):
                candidates = [f for f in os.listdir(full_path) if f.endswith(".json")]
                if candidates:
                    full_path = os.path.join(full_path, candidates[0])

            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            rows = data if isinstance(data, list) else data.get("data", data.get("rows", []))
            for row in rows:
                if isinstance(row, dict):
                    raw_inputs = row.get("inputs", [])
                    if isinstance(raw_inputs, str):
                        raw_inputs = [raw_inputs]
                    entries.append(RubricEntry(
                        name=row.get("name"),
                        dataset=row.get("dataset"),
                        use_case=row.get("use_case"),
                        inputs=raw_inputs,
                        input_variant_count=row.get("# input variants", len(raw_inputs)),
                        author=row.get("author"),
                        full_path=row.get("full_path"),
                    ))
    except Exception as exc:
        logger.warning("Could not load rubrics.json table: %s", exc)
    return entries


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


def _build_feedback(assessment: Any) -> FeedbackSnapshot:
    fb = assessment.feedback
    return FeedbackSnapshot(
        scorer_name=getattr(assessment, "name", ""),
        value=fb.value if fb else None,
        rationale=fb.rationale if fb else None,
        metadata=getattr(assessment, "metadata", None),
        source_type=(
            str(fb.source.source_type) if fb and fb.source else None
        ),
        source_id=(
            fb.source.source_id if fb and fb.source else None
        ),
        error=fb.error if fb else None,
    )


def _build_traces(raw_traces: list[Trace]) -> list[TraceSnapshot]:
    snapshots: list[TraceSnapshot] = []
    for trace in raw_traces:
        use_case, dataset_id = _extract_span_attributes(trace)

        ts = TraceSnapshot(
            trace_id=trace.info.trace_id,
            request_id=trace.info.request_id,
            inputs=_parse_json(trace.data.request if trace.data else None),
            outputs=_parse_json(trace.data.response if trace.data else None),
            use_case=use_case,
            dataset_id=dataset_id,
            execution_duration_ms=trace.info.execution_duration,
        )

        if not trace.info.assessments:
            snapshots.append(ts)
            continue

        for assessment in trace.info.assessments:
            name = getattr(assessment, "name", "")
            fb_snap = _build_feedback(assessment)

            if name in ("RubricV2", "Rubric"):
                ts.rubric_feedback = fb_snap
            elif name == "ordinal_grade":
                ts.ordinal_grade = (
                    assessment.feedback.value if assessment.feedback else None
                )
            elif name.startswith("errors_"):
                ts.error_mode_feedbacks.append(fb_snap)
            elif name in QUALITY_SCORER_NAMES:
                ts.quality_feedbacks.append(fb_snap)
            else:
                ts.other_feedbacks.append(fb_snap)

        snapshots.append(ts)
    return snapshots


def _build_metrics(raw_metrics: dict[str, float]) -> MetricsSnapshot:
    ms = MetricsSnapshot(raw_metrics=dict(raw_metrics))

    # Execution time
    ms.execution_time.p50_s = _safe_float(raw_metrics.get("execution_time_p50_s"))
    ms.execution_time.p90_s = _safe_float(raw_metrics.get("execution_time_p90_s"))
    ms.execution_time.p95_s = _safe_float(raw_metrics.get("execution_time_p95_s"))

    # Token usage
    ms.token_usage.avg_prompt_tokens = _safe_int(raw_metrics.get("avg_prompt_tokens"))
    ms.token_usage.avg_completion_tokens = _safe_int(raw_metrics.get("avg_completion_tokens"))
    ms.token_usage.avg_total_tokens = _safe_int(raw_metrics.get("avg_total_tokens"))
    ms.token_usage.avg_reasoning_tokens = _safe_int(raw_metrics.get("avg_reasoning_tokens"))
    ms.token_usage.avg_cached_tokens = _safe_int(raw_metrics.get("avg_cached_tokens"))
    ms.token_usage.avg_llm_calls_per_trace = _safe_int(raw_metrics.get("avg_llm_calls_per_trace"))
    ms.token_usage.total_llm_calls = _safe_int(raw_metrics.get("total_llm_calls"))

    # Pass rate
    ms.pass_rate.max_k = _safe_int(raw_metrics.get("max_k"))
    for key, val in raw_metrics.items():
        m = _PASS_AT_RE.match(key)
        if m:
            ms.pass_rate.pass_at[int(m.group(1))] = val
            continue
        m = _PASS_POWER_RE.match(key)
        if m:
            ms.pass_rate.pass_power[int(m.group(1))] = val

    # Threshold
    ms.threshold.eval_pass = _safe_float(raw_metrics.get("eval.pass"))
    ms.threshold.eval_good_pct = _safe_float(raw_metrics.get("eval.good_pct"))

    # Scorer averages: collect {scorer}_avg and {scorer}_avg_{use_case}
    scorer_overall: dict[str, float] = {}
    scorer_by_uc: dict[str, dict[str, float]] = {}

    skip_prefixes = (
        "execution_time", "avg_prompt", "avg_completion", "avg_total",
        "avg_reasoning", "avg_cached", "avg_llm", "total_llm",
        "pass@", "pass^", "max_k", "eval.",
        "prompt_tokens", "completion_tokens", "total_tokens",
        "reasoning_tokens", "cached_tokens", "llm_calls",
    )
    for key, val in raw_metrics.items():
        if any(key.startswith(p) for p in skip_prefixes):
            continue

        m = _SCORER_AVG_UC_RE.match(key)
        if m:
            scorer = m.group(1)
            uc = m.group(2)
            scorer_by_uc.setdefault(scorer, {})[uc] = val
            continue

        m = _SCORER_AVG_RE.match(key)
        if m:
            scorer_overall[m.group(1)] = val

    all_scorer_names = set(scorer_overall.keys()) | set(scorer_by_uc.keys())
    for name in sorted(all_scorer_names):
        ms.scorer_averages.append(ScorerAverage(
            scorer_name=name,
            overall_avg=scorer_overall.get(name, 0.0),
            per_use_case=scorer_by_uc.get(name, {}),
        ))

    return ms


def _build_artifacts(client: Any, run_id: str) -> list[ArtifactInfo]:
    infos: list[ArtifactInfo] = []
    try:
        for art in client.list_artifacts(run_id):
            infos.append(ArtifactInfo(
                path=art.path,
                file_size=art.file_size,
                is_dir=art.is_dir,
            ))
    except Exception as exc:
        logger.warning("Could not list artifacts: %s", exc)
    return infos


def _build_dataset_inputs(run: Any) -> list[DatasetInputInfo]:
    infos: list[DatasetInputInfo] = []
    if not run.inputs or not run.inputs.dataset_inputs:
        return infos
    for di in run.inputs.dataset_inputs:
        ds = di.dataset
        infos.append(DatasetInputInfo(
            name=ds.name if ds else None,
            digest=ds.digest if ds else None,
            source_type=ds.source_type if ds else None,
        ))
    return infos


# ===================================================================
# Main fetch
# ===================================================================

def fetch_run_snapshot(run_id: str, experiment_id: str | None = None) -> EvalRunSnapshot:
    """Fetch all data for a run and return a structured snapshot.

    Parameters
    ----------
    run_id : str
        MLflow run ID.
    experiment_id : str | None
        MLflow experiment ID. If None, derived from the run automatically.
    """
    from r1_evals.config import setup_mlflow

    setup_mlflow()
    client = mlflow.MlflowClient()

    logger.info("Fetching run %s ...", run_id[:8])
    run = client.get_run(run_id)

    if experiment_id is None:
        experiment_id = run.info.experiment_id
        logger.info("Resolved experiment ID: %s", experiment_id)

    experiment = client.get_experiment(experiment_id)

    exp_name = experiment.name if experiment else ""
    exp_desc = None
    if experiment and experiment.tags:
        exp_desc = experiment.tags.get("mlflow.note.content")

    params = dict(run.data.params) if run.data.params else {}
    tags = dict(run.data.tags) if run.data.tags else {}
    raw_metrics = dict(run.data.metrics) if run.data.metrics else {}

    logger.info("Fetching traces...")
    mlflow.set_experiment(experiment_id=experiment_id)
    raw_traces = mlflow.search_traces(run_id=run_id, return_type="list")
    if not isinstance(raw_traces, list):
        raw_traces = []
    logger.info("Found %d traces", len(raw_traces))

    logger.info("Building snapshot...")
    snapshot = EvalRunSnapshot(
        run_id=run_id,
        experiment_id=experiment_id,
        experiment_name=exp_name,
        experiment_description=exp_desc,
        identity=_build_identity(run),
        config=_build_config(params),
        eval_context=_build_eval_context(tags),
        rubrics=_build_rubrics_from_table(client, run_id),
        traces=_build_traces(raw_traces),
        metrics=_build_metrics(raw_metrics),
        artifacts=_build_artifacts(client, run_id),
        dataset_inputs=_build_dataset_inputs(run),
    )
    logger.info("Snapshot built successfully")
    return snapshot


# ===================================================================
# Pretty printing
# ===================================================================

def _ts(ms: int | None) -> str:
    if ms is None:
        return "—"
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )


def _pct(val: float | None) -> str:
    if val is None:
        return "—"
    return f"{val:.1%}"


def _val(v: Any) -> str:
    if v is None:
        return "—"
    return str(v)


def print_snapshot(snap: EvalRunSnapshot) -> None:
    """Print a structured summary of the snapshot to stdout."""
    w = 78
    sep = "=" * w

    print(f"\n{sep}")
    print(f"  r1_evals Run Snapshot")
    print(f"  Run:        {snap.run_id}")
    print(f"  Experiment: {snap.experiment_name} ({snap.experiment_id})")
    if snap.experiment_description:
        print(f"  Desc:       {snap.experiment_description[:100]}")
    print(sep)

    # 1. Identity
    ident = snap.identity
    print(f"\n{'─' * w}")
    print("  1. RUN IDENTITY & GIT PROVENANCE (agent project)")
    print(f"{'─' * w}")
    print(f"  Git commit:  {_val(ident.git_commit)}")
    print(f"  Git branch:  {_val(ident.git_branch)}")
    print(f"  Repo URL:    {_val(ident.git_repo_url)}")
    print(f"  Status:      {ident.status}")
    print(f"  Start:       {_ts(ident.start_time_ms)}")
    print(f"  End:         {_ts(ident.end_time_ms)}")

    # 2. Config
    cfg = snap.config
    print(f"\n{'─' * w}")
    print("  2. RUN CONFIGURATION (params)")
    print(f"{'─' * w}")
    print("  From invoke-and-evaluate:")
    print(f"    runner_class:    {_val(cfg.runner_class)}")
    print(f"    runner_name:     {_val(cfg.runner_name)}")
    print(f"    config_version:  {_val(cfg.config_version)}")
    print(f"    eval_set:        {_val(cfg.eval_set)}")
    print(f"    rubrics_count:   {_val(cfg.rubrics_count)}")
    print(f"    n_repetitions:   {_val(cfg.n_repetitions)}")
    print(f"    max_rubrics:     {_val(cfg.max_rubrics)}")
    print(f"    n_variants:      {_val(cfg.n_variants)}")
    print(f"    dataset:         {_val(cfg.dataset)}")
    if cfg.runner_params:
        print("  Runner-specific params:")
        for k, v in sorted(cfg.runner_params.items()):
            print(f"    {k}: {v}")
    print("  From log-tags:")
    print(f"    eval.agent:          {_val(cfg.eval_agent)}")
    print(f"    eval.eval_set:       {_val(cfg.eval_eval_set)}")
    print(f"    eval.dataset:        {_val(cfg.eval_dataset)}")
    print(f"    eval.model_name:     {_val(cfg.eval_model_name)}")
    print(f"    eval.config_version: {_val(cfg.eval_config_version)}")
    print(f"    eval.rubrics_count:  {_val(cfg.eval_rubrics_count)}")
    print(f"    eval.sample_size:    {_val(cfg.eval_sample_size)}")
    print(f"    eval.threshold:      {_val(cfg.eval_threshold)}")

    # 3. Eval context
    ctx = snap.eval_context
    print(f"\n{'─' * w}")
    print("  3. EVAL CONTEXT (tags)")
    print(f"{'─' * w}")
    print(f"  scorer_model:       {_val(ctx.scorer_model)}")
    print(f"  repo:               {_val(ctx.repo)}")
    print(f"  team:               {_val(ctx.team)}")
    print(f"  source:             {_val(ctx.source)}")
    print(f"  branch:             {_val(ctx.branch)}")
    print(f"  git_sha:            {_val(ctx.git_sha)}")
    print(f"  dirty:              {_val(ctx.dirty)}")
    print(f"  run_type:           {_val(ctx.run_type)}")
    print(f"  triggered_by_user:  {_val(ctx.triggered_by_user)}")
    print(f"  environment:        {_val(ctx.environment)}")
    print(f"  pr_number:          {_val(ctx.pr_number)}")

    # 4. Rubrics
    print(f"\n{'─' * w}")
    print(f"  4. RUBRICS ({len(snap.rubrics)} loaded)")
    print(f"{'─' * w}")
    if snap.rubrics:
        uc_counts: dict[str, int] = {}
        ds_counts: dict[str, int] = {}
        for r in snap.rubrics:
            uc_counts[r.use_case or "unknown"] = uc_counts.get(r.use_case or "unknown", 0) + 1
            ds_counts[r.dataset or "unknown"] = ds_counts.get(r.dataset or "unknown", 0) + 1
        print("  By dataset:")
        for ds, cnt in sorted(ds_counts.items()):
            print(f"    {ds}: {cnt}")
        print("  By use case:")
        for uc, cnt in sorted(uc_counts.items()):
            print(f"    {uc}: {cnt}")
    else:
        print("  (no rubrics.json table found)")

    # 5. Traces
    print(f"\n{'─' * w}")
    print(f"  5. TRACES ({len(snap.traces)} total)")
    print(f"{'─' * w}")
    if snap.traces:
        with_rubric = sum(1 for t in snap.traces if t.rubric_feedback is not None)
        with_grade = sum(1 for t in snap.traces if t.ordinal_grade is not None)
        with_quality = sum(1 for t in snap.traces if t.quality_feedbacks)
        with_errors = sum(1 for t in snap.traces if t.error_mode_feedbacks)
        with_other = sum(1 for t in snap.traces if t.other_feedbacks)

        durations = [
            t.execution_duration_ms for t in snap.traces
            if t.execution_duration_ms is not None
        ]
        print(f"  Traces with rubric feedback:      {with_rubric}")
        print(f"  Traces with ordinal grade:         {with_grade}")
        print(f"  Traces with quality feedbacks:      {with_quality}")
        print(f"  Traces with error mode feedbacks:   {with_errors}")
        print(f"  Traces with other feedbacks:        {with_other}")
        if durations:
            print(f"  Duration range:  {min(durations)/1000:.1f}s – {max(durations)/1000:.1f}s")

        # Grade distribution
        grades: dict[str, int] = {}
        for t in snap.traces:
            if t.ordinal_grade:
                grades[t.ordinal_grade] = grades.get(t.ordinal_grade, 0) + 1
        if grades:
            print("  Ordinal grade distribution:")
            for grade in ["Good", "Acceptable", "Partial", "Poor", "Critical Error"]:
                cnt = grades.get(grade, 0)
                total = sum(grades.values())
                pct = cnt / total * 100 if total else 0
                bar = "█" * int(pct / 2)
                print(f"    {grade:<16} {cnt:>4}  ({pct:5.1f}%)  {bar}")

        # Scorer names summary
        all_scorer_names: set[str] = set()
        for t in snap.traces:
            for fb in t.quality_feedbacks + t.error_mode_feedbacks + t.other_feedbacks:
                all_scorer_names.add(fb.scorer_name)
            if t.rubric_feedback:
                all_scorer_names.add(t.rubric_feedback.scorer_name)
        if all_scorer_names:
            print(f"  Scorers applied ({len(all_scorer_names)}):")
            for name in sorted(all_scorer_names):
                print(f"    - {name}")
    else:
        print("  (no traces found)")

    # 6. Metrics
    ms = snap.metrics
    print(f"\n{'─' * w}")
    print("  6. METRICS")
    print(f"{'─' * w}")

    if ms.scorer_averages:
        print("  Scorer averages:")
        for sa in ms.scorer_averages:
            print(f"    {sa.scorer_name}: {sa.overall_avg:.4f}")
            for uc, val in sorted(sa.per_use_case.items()):
                print(f"      └─ {uc}: {val:.4f}")

    et = ms.execution_time
    if any(v is not None for v in [et.p50_s, et.p90_s, et.p95_s]):
        print(f"  Execution time:  p50={_val(et.p50_s)}s  p90={_val(et.p90_s)}s  p95={_val(et.p95_s)}s")

    tu = ms.token_usage
    if tu.avg_total_tokens is not None:
        print(f"  Token usage (avg/trace):  prompt={_val(tu.avg_prompt_tokens)}  "
              f"completion={_val(tu.avg_completion_tokens)}  total={_val(tu.avg_total_tokens)}")
        if tu.avg_reasoning_tokens:
            print(f"    reasoning={_val(tu.avg_reasoning_tokens)}  "
                  f"cached={_val(tu.avg_cached_tokens)}")
        print(f"    LLM calls: avg={_val(tu.avg_llm_calls_per_trace)}/trace  "
              f"total={_val(tu.total_llm_calls)}")

    pr = ms.pass_rate
    if pr.pass_at:
        parts = [f"pass@{k}={v:.4f}" for k, v in sorted(pr.pass_at.items())]
        print(f"  Pass rate:  {', '.join(parts)}")
    if pr.pass_power:
        parts = [f"pass^{k}={v:.4f}" for k, v in sorted(pr.pass_power.items())]
        print(f"  Pass power: {', '.join(parts)}")

    th = ms.threshold
    if th.eval_pass is not None:
        result = "PASSED" if th.eval_pass >= 1.0 else "FAILED"
        print(f"  Threshold:  {result}  (good_pct={_val(th.eval_good_pct)}%)")

    # 7. Artifacts
    print(f"\n{'─' * w}")
    print(f"  7. ARTIFACTS ({len(snap.artifacts)})")
    print(f"{'─' * w}")
    for art in snap.artifacts:
        size_str = f"  ({art.file_size} bytes)" if art.file_size else ""
        dir_str = "  [dir]" if art.is_dir else ""
        print(f"    {art.path}{size_str}{dir_str}")

    # 8. Dataset inputs
    if snap.dataset_inputs:
        print(f"\n{'─' * w}")
        print(f"  8. DATASET INPUTS ({len(snap.dataset_inputs)})")
        print(f"{'─' * w}")
        for di in snap.dataset_inputs:
            print(f"    {_val(di.name)}  digest={_val(di.digest)}  type={_val(di.source_type)}")

    print(f"\n{sep}\n")


# ===================================================================
# CLI
# ===================================================================

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspect an r1_evals MLflow run and print/save its full structure.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              %(prog)s --run-id abc123
              %(prog)s --run-id abc123 --output snapshot.pkl
              %(prog)s --run-id abc123 --experiment-id 12345
        """),
    )
    parser.add_argument("--run-id", required=True, help="MLflow run ID")
    parser.add_argument(
        "--experiment-id", default=None,
        help="MLflow experiment ID (optional, derived from run if omitted)",
    )
    parser.add_argument(
        "--output", "-o", default=None,
        help="Path to save pickled EvalRunSnapshot (e.g. snapshot.pkl)",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Enable debug logging",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    snapshot = fetch_run_snapshot(args.run_id, experiment_id=args.experiment_id)
    print_snapshot(snapshot)

    if args.output:
        with open(args.output, "wb") as f:
            pickle.dump(snapshot, f)
        print(f"Snapshot saved to {args.output}")
        print(f"Load with: snapshot = pickle.load(open('{args.output}', 'rb'))")


if __name__ == "__main__":
    main()

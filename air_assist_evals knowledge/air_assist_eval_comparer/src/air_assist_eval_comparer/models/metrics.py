"""Aggregate metric models extracted from MLflow run data."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExecutionTimeMetrics:
    """Aggregate execution time percentiles in seconds."""

    p50_s: float | None
    p90_s: float | None
    p95_s: float | None


@dataclass(frozen=True)
class TokenUsageMetrics:
    """Aggregate token usage averages and totals across all traces."""

    avg_prompt_tokens: int | None
    avg_completion_tokens: int | None
    avg_total_tokens: int | None
    avg_reasoning_tokens: int | None
    avg_cached_tokens: int | None
    avg_llm_calls_per_trace: int | None
    total_llm_calls: int | None


@dataclass(frozen=True)
class PassRateMetrics:
    """Pass@k and pass^k probabilistic metrics."""

    total_pass_rate: float | None
    max_k: int | None
    pass_at_k: dict[int, float]
    pass_power_k: dict[int, float]


@dataclass(frozen=True)
class ScorerAggregate:
    """Per-scorer average score, overall and broken down by use case."""

    scorer_name: str
    overall_avg: float
    per_use_case: dict[str, float]


@dataclass(frozen=True)
class RunMetrics:
    """All aggregate metrics for a single evaluation run."""

    execution_time: ExecutionTimeMetrics
    token_usage: TokenUsageMetrics
    pass_rate: PassRateMetrics
    scorer_aggregates: tuple[ScorerAggregate, ...]
    raw: dict[str, float]

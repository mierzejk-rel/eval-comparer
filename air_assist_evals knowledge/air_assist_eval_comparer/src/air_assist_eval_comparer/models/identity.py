"""Run identity and parameter models."""

from dataclasses import dataclass
from datetime import datetime

KNOWN_PARAM_KEYS = frozenset({
    "runner_class",
    "runner_name",
    "config_version",
    "eval_set",
    "rubrics_count",
    "n_repetitions",
    "max_rubrics",
    "n_variants",
    "dataset",
    "model",
    "temperature",
    "top_p",
    "model_version",
    "workspace_id",
    "subset_id",
    "response_format",
    "config_metadata_version",
    "required_tools",
})


@dataclass(frozen=True)
class RunIdentity:
    """Git provenance, timing, and scorer identity for an evaluation run."""

    git_commit: str | None
    git_branch: str | None
    git_repo_url: str | None
    source_type: str | None
    scorer_model: str | None
    start_time_utc: datetime | None
    end_time_utc: datetime | None
    status: str
    lifecycle_stage: str


@dataclass(frozen=True)
class RunParams:
    """Flat MLflow run parameters logged by invoke_and_evaluate and AirAssistRunner."""

    runner_class: str | None
    runner_name: str | None
    config_version: str | None
    eval_set: str | None
    rubrics_count: int | None
    n_repetitions: int | None
    max_rubrics: int | None
    n_variants: int | None
    dataset: str | None
    model: str | None
    temperature: str | None
    top_p: str | None
    model_version: str | None
    workspace_id: str | None
    subset_id: str | None
    response_format: str | None
    config_metadata_version: str | None
    required_tools: str | None
    extra: dict[str, str]

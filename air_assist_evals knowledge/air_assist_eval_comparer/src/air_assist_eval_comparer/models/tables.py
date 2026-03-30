"""Models for MLflow table artifacts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RubricEntry:
    """Row from the rubrics.json table artifact."""

    name: str | None
    dataset: str | None
    use_case: str | None
    inputs: tuple[str, ...]
    input_variant_count: int
    author: str | None
    full_path: str | None

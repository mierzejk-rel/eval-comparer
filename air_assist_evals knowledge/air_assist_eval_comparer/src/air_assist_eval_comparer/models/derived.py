"""Derived metrics computed from trace data, matching dashboard-level aggregations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GradeCount:
    """Counts of each ordinal grade level."""

    good: int
    acceptable: int
    partial: int
    poor: int
    critical_error: int
    total: int

    @property
    def good_pct(self) -> float:
        """Percentage of Good grades."""
        return (self.good / self.total * 100) if self.total > 0 else 0.0

    @property
    def acceptable_pct(self) -> float:
        """Percentage of Acceptable grades."""
        return (self.acceptable / self.total * 100) if self.total > 0 else 0.0

    @property
    def partial_pct(self) -> float:
        """Percentage of Partial grades."""
        return (self.partial / self.total * 100) if self.total > 0 else 0.0

    @property
    def poor_pct(self) -> float:
        """Percentage of Poor grades."""
        return (self.poor / self.total * 100) if self.total > 0 else 0.0

    @property
    def critical_error_pct(self) -> float:
        """Percentage of Critical Error grades."""
        return (self.critical_error / self.total * 100) if self.total > 0 else 0.0

    @property
    def pass_rate(self) -> float:
        """Fraction of traces with passing grades (Good + Acceptable)."""
        return ((self.good + self.acceptable) / self.total) if self.total > 0 else 0.0


@dataclass(frozen=True)
class UseCaseBreakdown:
    """Grade distribution and trace membership for a single use case."""

    use_case: str
    display_name: str
    grades: GradeCount
    trace_ids: tuple[str, ...]


@dataclass(frozen=True)
class ErrorModeOccurrence:
    """An error mode and the traces it affected."""

    name: str
    count: int
    affected_trace_ids: tuple[str, ...]


@dataclass(frozen=True)
class DerivedMetrics:
    """Dashboard-equivalent values derived from trace data (not logged to MLflow)."""

    overall_grades: GradeCount
    per_use_case: tuple[UseCaseBreakdown, ...]
    error_modes: tuple[ErrorModeOccurrence, ...]

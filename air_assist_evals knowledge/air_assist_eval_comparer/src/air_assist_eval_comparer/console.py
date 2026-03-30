"""Rich-based console progress display and summary reporting."""

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from air_assist_eval_comparer.loader import LOAD_STEPS
from air_assist_eval_comparer.models.run_data import EvalRunData

_N_STEPS = len(LOAD_STEPS) - 1  # "Done" is the final state, not a work step


class LoadProgress:
    """Live-updating progress display for loading two evaluation runs."""

    def __init__(self, left_run_id: str, right_run_id: str) -> None:
        self._console = Console()
        self._left_id = left_run_id[:8]
        self._right_id = right_run_id[:8]
        self._left_step_idx = 0
        self._left_detail = "Waiting..."
        self._right_step_idx = 0
        self._right_detail = "Waiting..."
        self._live: Live | None = None

    def __enter__(self) -> "LoadProgress":
        """Start the live display."""
        self._live = Live(
            self._render(),
            console=self._console,
            refresh_per_second=8,
        )
        self._live.__enter__()
        return self

    def __exit__(self, *args: object) -> None:
        """Stop the live display."""
        if self._live:
            self._live.__exit__(*args)

    def update_left(self, step: str, detail: str) -> None:
        """Update the left run progress line."""
        if step in LOAD_STEPS:
            self._left_step_idx = LOAD_STEPS.index(step)
        self._left_detail = detail
        if self._live:
            self._live.update(self._render())

    def update_right(self, step: str, detail: str) -> None:
        """Update the right run progress line."""
        if step in LOAD_STEPS:
            self._right_step_idx = LOAD_STEPS.index(step)
        self._right_detail = detail
        if self._live:
            self._live.update(self._render())

    def _render(self) -> Panel:
        """Build the live display panel."""
        table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
        table.add_column("Label", style="bold", width=12)
        table.add_column("ID", width=12)
        table.add_column("Status", ratio=1)
        table.add_column("Step", justify="right", width=8)

        table.add_row(
            "Left run",
            f"[bold cyan]{self._left_id}[/]",
            Text(self._left_detail, style="green" if self._left_step_idx >= _N_STEPS else "cyan"),
            f"[{self._left_step_idx}/{_N_STEPS}]",
        )
        table.add_row(
            "Right run",
            f"[bold cyan]{self._right_id}[/]",
            Text(self._right_detail, style="green" if self._right_step_idx >= _N_STEPS else "dim"),
            f"[{self._right_step_idx}/{_N_STEPS}]",
        )

        return Panel(table, title="[bold]Loading Air Assist Eval Runs[/]", border_style="blue")

    def print_summary(self, left: EvalRunData, right: EvalRunData) -> None:
        """Print a summary table of loaded data cardinalities."""
        table = Table(title="[bold]Load Summary[/]", show_lines=False, padding=(0, 2))
        table.add_column("Object Type", style="bold")
        table.add_column("Left Run", justify="right", style="cyan")
        table.add_column("Right Run", justify="right", style="cyan")

        rows: list[tuple[str, int, int]] = [
            ("Traces", len(left.traces), len(right.traces)),
            (
                "Feedbacks (total)",
                sum(len(t.feedbacks) for t in left.traces),
                sum(len(t.feedbacks) for t in right.traces),
            ),
            (
                "Scorer Aggregates",
                len(left.metrics.scorer_aggregates),
                len(right.metrics.scorer_aggregates),
            ),
            ("Rubric Entries", len(left.rubric_entries), len(right.rubric_entries)),
            (
                "Use Cases",
                len(left.derived.per_use_case),
                len(right.derived.per_use_case),
            ),
            (
                "Error Mode Occurrences",
                len(left.derived.error_modes),
                len(right.derived.error_modes),
            ),
        ]

        for label, l_count, r_count in rows:
            table.add_row(label, str(l_count), str(r_count))

        self._console.print()
        self._console.print(table)

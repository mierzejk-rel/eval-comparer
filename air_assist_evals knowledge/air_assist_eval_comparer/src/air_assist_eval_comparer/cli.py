"""Command-line interface for Air Assist Eval Comparer."""

import click

from air_assist_eval_comparer.console import LoadProgress
from air_assist_eval_comparer.loader import load_run


@click.group(help="Air Assist Eval Comparer CLI.")
def cli() -> None:
    """Entry point for the Air Assist Eval Comparer CLI."""


@cli.command()
@click.option(
    "--run-id-left",
    required=True,
    help="MLflow run ID for the left (baseline) run.",
)
@click.option(
    "--experiment-id-left",
    default=None,
    help="MLflow experiment ID for the left run. Optional; derived from the run if omitted.",
)
@click.option(
    "--run-id-right",
    required=True,
    help="MLflow run ID for the right (candidate) run.",
)
@click.option(
    "--experiment-id-right",
    default=None,
    help="MLflow experiment ID for the right run. Optional; derived from the run if omitted.",
)
def load(
    run_id_left: str,
    experiment_id_left: str | None,
    run_id_right: str,
    experiment_id_right: str | None,
) -> None:
    """Load two evaluation runs from MLflow and print a comparison summary.

    Examples
    --------
    Load two runs with experiment IDs for faster lookup::

        uv run air-assist-eval-comparer load \\
            --run-id-left abc123 --experiment-id-left 12345 \\
            --run-id-right def456 --experiment-id-right 12345

    Load two runs without experiment IDs (resolved automatically)::

        uv run air-assist-eval-comparer load \\
            --run-id-left abc123 --run-id-right def456
    """
    with LoadProgress(run_id_left, run_id_right) as progress:
        left = load_run(
            run_id_left,
            experiment_id_left,
            on_progress=progress.update_left,
        )
        right = load_run(
            run_id_right,
            experiment_id_right,
            on_progress=progress.update_right,
        )

    progress.print_summary(left, right)


def main() -> None:
    """Execute the Air Assist Eval Comparer CLI."""
    cli()


if __name__ == "__main__":
    main()

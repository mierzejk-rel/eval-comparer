# Air Assist Eval Comparer

Load and compare two Air Assist evaluation runs from MLflow.

## Usage

```bash
uv run air-assist-eval-comparer load \
    --run-id-left <run_id> --run-id-right <run_id>
```

Optional `--experiment-id-left` / `--experiment-id-right` flags speed up trace lookup.

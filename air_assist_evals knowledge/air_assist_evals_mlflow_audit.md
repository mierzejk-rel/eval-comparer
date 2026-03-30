# air_assist_evals MLflow Logging Audit

What values does the `air-assist-evals eval-flow` command log to MLflow, and what information is available for comparing two evaluation runs?

## Reading Guide: Stability Classification

Every logged value in this audit is tagged with a **stability class**:

- **STRUCTURAL** -- baked into Python code; changes only on a code or wheel release.
- **DATA-DRIVEN** -- resolved at runtime from TOML config files or rubric TOML files; can change without a code change.
- **DYNAMIC** -- computed at runtime from model responses, LLM judge output, or trace data; different every run.

A companion point-in-time snapshot of all data-driven values is included in the appendix (as of March 2026).

---

## Executive Summary

`uv run air-assist-evals eval-flow` is a thin CLI wrapper that delegates the heavy lifting to `r1_evals.workflows.invoke_and_evaluate`. The command:

1. Parses CLI options (dataset, model-version, experiment-name, eval set choice, etc.).
2. Iterates over the requested datasets, creating **one MLflow run per dataset**.
3. For each dataset, calls `invoke_and_evaluate` with `AirAssistRunner` (a `LangChainRunner` subclass).
4. `invoke_and_evaluate` handles: experiment setup, git tags, run params, rubric loading, model invocation (with `mlflow.start_span` per rubric), trace flush, execution-time and token-usage metrics, LLM-as-judge scoring, ordinal grading, aggregate metrics, pass-rate metrics, and optional dashboard report.

Two packages participate:

| Package | Role | Identity logged? |
|---------|------|------------------|
| **air-assist-agent** (including `air_assist_evals`) | The solution being evaluated; provides `AirAssistRunner` | Yes -- git commit, branch, dirty state |
| **r1_evals** (from `air_research`) | Evaluation framework / testbench; installed as a wheel | No -- no version, commit, or hash logged |

`r1_evals` is not purely generic -- it ships air_assist-specific eval set configs (`air_assist_v2.toml`, `air_assist_v2_minimal.toml`), a task definition (`tasks/air_assist.toml`), and 224 rubric TOML files under `rubrics/rubric_data/air_assist/`.

---

## 1. CLI-to-MLflow Pipeline Overview

```
uv run air-assist-evals eval-flow
  └─ commands/run_eval_flow.py: eval_flow()
       ├─ Chooses eval set: "air_assist_v2" (--full-evals) or "air_assist_v2_minimal" (default)
       ├─ Patches r1_rate_limiter for gpt-5.1
       └─ orchestration.py: run_air_assist_eval_flow()
            ├─ mlflow.set_tracking_uri() + mlflow.login()
            ├─ get_full_experiment_name()  (prepends /Users/{user}@relativity.com/)
            └─ FOR EACH dataset:
                 ├─ asyncio.run(invoke_and_evaluate(...))   ← r1_evals
                 │    ├─ _setup_experiment()
                 │    ├─ mlflow.start_run()
                 │    ├─ set_mlflow_git_tags()              [new runs only]
                 │    ├─ _log_run_params()                  [new runs only]
                 │    ├─ runner.log_model_artifact()         [no-op for AirAssistRunner]
                 │    ├─ compute_invocation_plan()
                 │    ├─ _invoke_from_plan()                 ← mlflow.start_span per rubric
                 │    ├─ _log_post_invocation_metrics()
                 │    │    ├─ mlflow.flush_trace_async_logging()
                 │    │    ├─ log_execution_time_percentiles()
                 │    │    ├─ log_token_usage_metrics()
                 │    │    ├─ evaluate_run_async()            ← scoring + feedback + ordinal + aggregates
                 │    │    └─ calculate_pass_rate() → mlflow.log_metrics()
                 │    └─ _generate_report()                  [if --generate-report]
                 └─ mlflow.flush_trace_async_logging()
            os._exit(0)   ← avoids MLflow/LangChain atexit hang
```

**Source files:**
- `air_assist_evals/commands/run_eval_flow.py` -- CLI entry point
- `air_assist_evals/orchestration.py` -- per-dataset loop
- `air_assist_evals/runner.py` -- `AirAssistRunner(LangChainRunner)`
- `r1_evals/workflows/invoke_and_evaluate.py` -- core pipeline
- `r1_evals/workflows/orchestration.py` -- scoring, ordinal grading, aggregate metrics

---

## 2. Eval Sets

The eval set determines which scorers are applied. The choice is **DATA-DRIVEN** (from TOML config files in `r1_evals/configs/`).

### `air_assist_v2_minimal` (default)

| # | Scorer Name | Type | Source |
|---|-------------|------|--------|
| 1 | `RubricV2` | `rubric_v2` | `air_assist/**/*.rubric.toml` (224 rubrics) |

### `air_assist_v2` (with `--full-evals`)

| # | Scorer Name | Type | Feedback Value Type |
|---|-------------|------|---------------------|
| 1 | `source_fidelity` | `custom_guidelines` | `"true"` / `"false"` / `"unknown"` |
| 2 | `answer_completeness` | `custom_guidelines` | `"true"` / `"false"` / `"unknown"` |
| 3 | `entity_completeness` | `custom_guidelines` | `"true"` / `"false"` / `"unknown"` |
| 4 | `citation_attribution` | `custom_guidelines` | `"true"` / `"false"` / `"unknown"` |
| 5 | `citation_format_valid` | `custom_guidelines` | `"true"` / `"false"` / `"unknown"` |
| 6 | `citation_completeness` | `custom_guidelines` | `"true"` / `"false"` / `"unknown"` |
| 7 | `errors_opinion_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 8 | `errors_unsupported_assertion_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 9 | `errors_overstating_certainty_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 10 | `errors_citation_support_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 11 | `errors_paraphrase_drift_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 12 | `errors_context_stripping_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 13 | `errors_timeline_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 14 | `errors_entity_resolution_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 15 | `errors_attribution_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 16 | `errors_gap_acknowledgment_v2` | `error_mode` | `"true"` / `"false"` / `"unknown"` |
| 17 | `RubricV2` | `rubric_v2` | float 0.0--1.0 |
| 18 | `citation_validation` | `citation_validation` | per-citation + summary float |

The scorer names, their types, guidelines text, few-shot examples, and JSONPath expressions are all **DATA-DRIVEN** (from `r1_evals/configs/air_assist_v2.toml`). The available scorer types (`custom_guidelines`, `error_mode`, `rubric_v2`, `citation_validation`, etc.) are **STRUCTURAL** (defined in `r1_evals/config/scorer_factory.py`).

For `error_mode` scorers: `"true"` means the error IS present; `"false"` means no error. This is the opposite polarity from `custom_guidelines` where `"true"` means the guideline IS met.

---

## 3. AirAssistRunner -- What It Provides

`AirAssistRunner` extends `LangChainRunner` and is instantiated with `model_version` and `dataset` (enum name like `"EMC2"`).

### `get_name()` → `"air_assist"` (STRUCTURAL)

### `get_version()` → model_version string, e.g. `"2.20"` (DYNAMIC)

### `get_params()` → dict (DYNAMIC values, STRUCTURAL keys)

Returns a flat dict of OpenAI request body fields plus Air Assist-specific identifiers:

| Param Key | Source | Example Value | Stability |
|-----------|--------|---------------|-----------|
| `model` | `config.openai_request.to_request_body()` | `"gpt-4.1-2025-04-14"` | DYNAMIC |
| `temperature` | OpenAI request | `0.0` | DYNAMIC |
| `top_p` | OpenAI request (if set) | `1.0` | DYNAMIC |
| `response_format` | Class name of Pydantic schema | `"RagResponse"` | DYNAMIC |
| `model_version` | Constructor arg | `"2.23"` | DYNAMIC |
| `config_metadata_version` | `config.metadata.version` | `"2.23.1"` | DYNAMIC |
| `required_tools` | Comma-joined tool names | `"search,metadata"` | DYNAMIC |
| `workspace_id` | `DATASET_TO_WORKSPACE` lookup | `1030345` | DATA-DRIVEN |
| `subset_id` | `DATASET_TO_WORKSPACE` lookup | `"5a59f121-..."` | DATA-DRIVEN |

The set of keys depends on what `to_request_body()` returns (it filters out `openai.Omit` values), so it can vary by model config version. The `messages` and `tools` fields are explicitly dropped.

### `invoke_model()` → dict (DYNAMIC)

Calls `agent.evals_complete(messages, runtime_context=...)` and returns `result.model_dump()`. The output dict is set as the span output and becomes `trace.data.response` in MLflow. Its structure depends on the agent's response model.

---

## 4. Run Parameters (`mlflow.log_param` / `mlflow.log_params`)

Logged by `_log_run_params()` in `invoke_and_evaluate.py` on new runs only.

| Parameter | Value | Logged By | Stability |
|-----------|-------|-----------|-----------|
| `runner_class` | `"air_assist_evals.runner:AirAssistRunner"` | `mlflow.log_param` | STRUCTURAL |
| `runner_name` | `"air_assist"` | `mlflow.log_param` | STRUCTURAL |
| `config_version` | `runner.get_version()` (e.g. `"2.23"`) | `mlflow.log_param` | DYNAMIC |
| `model` | From `get_params()` | `mlflow.log_params` | DYNAMIC |
| `temperature` | From `get_params()` | `mlflow.log_params` | DYNAMIC |
| `top_p` | From `get_params()` (if present) | `mlflow.log_params` | DYNAMIC |
| `response_format` | From `get_params()` | `mlflow.log_params` | DYNAMIC |
| `model_version` | From `get_params()` | `mlflow.log_params` | DYNAMIC |
| `config_metadata_version` | From `get_params()` | `mlflow.log_params` | DYNAMIC |
| `required_tools` | From `get_params()` | `mlflow.log_params` | DYNAMIC |
| `workspace_id` | From `get_params()` | `mlflow.log_params` | DATA-DRIVEN |
| `subset_id` | From `get_params()` | `mlflow.log_params` | DATA-DRIVEN |
| `eval_set` | CLI `--full-evals` choice | `mlflow.log_param` | DATA-DRIVEN |
| `rubrics_count` | `len(rubrics)` after filtering | `mlflow.log_param` | DATA-DRIVEN |
| `n_repetitions` | Default `1` | `mlflow.log_param` | DYNAMIC |
| `max_rubrics` | CLI `--max-rubrics` (if set) | `mlflow.log_param` | DYNAMIC |
| `n_variants` | CLI `--n-variants` (if set) | `mlflow.log_param` | DYNAMIC |
| `dataset` | CLI `--dataset` filter value (e.g. `"EMC-2"`) | `mlflow.log_param` | DYNAMIC |

Note: the exact set of runner params can change if `AirAssistRunner.get_params()` is modified or if the OpenAI request config changes. All values are stringified via `str(v)`.

---

## 5. Run Tags (`mlflow.set_tag`)

### Git provenance tags (STRUCTURAL tag names, DYNAMIC values)

Logged by `set_mlflow_git_tags()` in `mlflow_logging.py`. Detects git from the **current working directory** (the `air-assist-agent` repo).

| Tag | Description |
|-----|-------------|
| `mlflow.source.type` | Always `"PROJECT"` |
| `mlflow.source.name` | Git repo URL |
| `mlflow.source.git.commit` | Git commit SHA |
| `mlflow.source.git.branch` | Git branch |
| `mlflow.source.git.repoURL` | Git repo URL |

### Scorer model tag

Logged by `evaluate_run_async()` in `orchestration.py` after scoring completes.

| Tag | Value | Stability |
|-----|-------|-----------|
| `eval.scorer_model` | `model` override or `"gpt-4.1-mini-2025-04-14"` (default) | STRUCTURAL default, DYNAMIC if overridden |

---

## 6. Run Metrics (`mlflow.log_metrics` / `MlflowClient().log_batch`)

### 6.1 Execution Time Metrics (STRUCTURAL keys, DYNAMIC values)

Logged by `log_execution_time_percentiles()` in `mlflow_logging.py`.

| Metric | Scope | Method |
|--------|-------|--------|
| `execution_time_s` | Per trace (step-indexed: step=0, 1, 2, ...) | `log_batch` |
| `execution_time_p50_s` | Aggregate 50th percentile | `log_batch` |
| `execution_time_p90_s` | Aggregate 90th percentile | `log_batch` |
| `execution_time_p95_s` | Aggregate 95th percentile | `log_batch` |

### 6.2 Token Usage Metrics (STRUCTURAL keys, DYNAMIC values)

Logged by `log_token_usage_metrics()` in `mlflow_logging.py`. Extraction method auto-detected: first tries AI messages in `$.messages` (LangChain style), then falls back to `$.usage` output field.

| Metric | Scope | Method |
|--------|-------|--------|
| `prompt_tokens` | Per trace (step-indexed) | `log_batch` |
| `completion_tokens` | Per trace (step-indexed) | `log_batch` |
| `total_tokens` | Per trace (step-indexed) | `log_batch` |
| `reasoning_tokens` | Per trace (step-indexed) | `log_batch` |
| `cached_tokens` | Per trace (step-indexed) | `log_batch` |
| `llm_calls_per_trace` | Per trace (step-indexed) | `log_batch` |
| `avg_prompt_tokens` | Aggregate average | `log_batch` |
| `avg_completion_tokens` | Aggregate average | `log_batch` |
| `avg_total_tokens` | Aggregate average | `log_batch` |
| `avg_reasoning_tokens` | Aggregate average | `log_batch` |
| `avg_cached_tokens` | Aggregate average | `log_batch` |
| `avg_llm_calls_per_trace` | Aggregate average | `log_batch` |
| `total_llm_calls` | Aggregate total | `log_batch` |

### 6.3 Aggregate Scorer Metrics (DATA-DRIVEN keys, DYNAMIC values)

Logged by `compute_aggregate_metrics()` in `aggregation.py` → `mlflow.log_metrics()` in `orchestration.py`.

| Metric Pattern | Description | Key Stability |
|----------------|-------------|---------------|
| `{scorer_name}_avg` | Mean score across all traces for each scorer | DATA-DRIVEN (scorer name from TOML) |
| `{scorer_name}_avg_{use_case}` | Mean score per use case (sanitized: spaces/hyphens → underscores, lowered) | DATA-DRIVEN (scorer name + use case from rubric meta) |

The scorer names come from the eval set TOML. The use case values come from rubric `[meta].use_case`. Both can change by editing TOML files.

For `custom_guidelines` and `error_mode` scorers, the categorical values `"true"` / `"false"` / `"unknown"` are converted to numeric: `"true"` → 1.0, `"false"` → 0.0, `"unknown"` → skipped (via `convert_feedback_value` in `normalization.py`).

**Example metric keys (as of March 2026, DATA-DRIVEN):**

With `air_assist_v2` eval set:
- `RubricV2_avg`, `RubricV2_avg_communications_analysis`, `RubricV2_avg_incident_event_analysis`, ...
- `source_fidelity_avg`, `source_fidelity_avg_communications_analysis`, ...
- `errors_opinion_v2_avg`, `errors_opinion_v2_avg_key_document_evidence_identification`, ...
- `citation_validation_summary_avg`, ...

### 6.4 Pass Rate Metrics (STRUCTURAL keys, DYNAMIC values)

Logged by `calculate_pass_rate()` in `metrics/pass_rate.py` → `mlflow.log_metrics()` in `invoke_and_evaluate.py`.

| Metric | Description |
|--------|-------------|
| `total_pass_rate` | Fraction of traces with passing grades (Good or Acceptable) |
| `max_k` | Maximum group size (repetitions or variants) |
| `pass@{k}` | Probability at least one of k attempts passes, for k=1..max_k |
| `pass^{k}` | Probability all k attempts pass, for k=1..max_k |

Passing grades: `{"Good", "Acceptable"}` (STRUCTURAL, defined in `pass_rate.py`).

---

## 7. Feedback / Assessments (`mlflow.log_feedback`)

Feedback is logged per trace, per scorer. The feedback structure depends on the scorer type.

### 7.1 RubricV2 Feedback (one per trace)

Logged by `_log_feedback()` in `orchestration.py`, produced by `RubricLLMJudgeScorerV2.score()`.

| Field | Value | Stability |
|-------|-------|-----------|
| `name` | `"RubricV2"` | STRUCTURAL |
| `value` | float 0.0--1.0 (weighted score: material=2, non-material=1; PASS=1.0, FAIL=0.0, UNDETERMINED=0.5) | DYNAMIC |
| `rationale` | Coalesced markdown with criteria table (columns: Material, Expectation, Analysis, Result) and detected error modes | DYNAMIC |
| `source.source_type` | `LLM_JUDGE` | STRUCTURAL |
| `source.source_id` | Rubric file path (e.g. `"021_incident_event_analysis.rubric.toml"`) | DATA-DRIVEN |
| `metadata.author` | From rubric `[meta].author` | DATA-DRIVEN |
| `metadata.date` | From rubric `[meta].date` | DATA-DRIVEN |
| `metadata.dataset_id` | From rubric `[meta].dataset_id` | DATA-DRIVEN |
| `metadata.task_name` | From rubric `[meta].task_name` (always `"air_assist"`) | DATA-DRIVEN |
| `metadata.use_case` | From rubric `[meta].use_case` (string or list) | DATA-DRIVEN |
| `metadata.version` | From rubric `[meta].version` | DATA-DRIVEN |
| `metadata.schema_version` | From rubric `[meta].schema_version` | DATA-DRIVEN |
| `metadata.comment` | From rubric `[meta].comment` (optional) | DATA-DRIVEN |
| `metadata.model` | LLM judge model used (e.g. `"gpt-4.1-mini-2025-04-14"`) | DYNAMIC |
| `metadata.detected_error_modes` | List of `{name, detected, rationale}` dicts for rubric-level error modes that were detected | DYNAMIC |

The **criteria** are embedded in the `rationale` as a markdown table. Each row represents one rubric expectation with: material flag (✓/○), expectation name, analysis rationale, and result (PASS/FAIL/UNDETERMINED). The criteria names come from the rubric `[[expectations]].name` field (DATA-DRIVEN). The states are STRUCTURAL (`PASS`, `FAIL`, `UNDETERMINED`).

Special case: if the trace has `TraceState.ERROR`, the scorer appends an `invocation_error` error mode and sets score to 0.0.

If no rubric matches the trace, feedback has `value="unknown"`, source_id=`"no_rubric_match"`, source_type=`CODE`.

### 7.2 CustomGuidelines Feedback (one per trace per scorer)

Logged for each `custom_guidelines` scorer in the eval set.

| Field | Value | Stability |
|-------|-------|-----------|
| `name` | Scorer name from TOML (e.g. `"source_fidelity"`) | DATA-DRIVEN |
| `value` | `"true"` / `"false"` / `"unknown"` (true = guideline met) | STRUCTURAL values, DYNAMIC selection |
| `rationale` | Markdown: assessment + rationale + evidence table (Source, Location, Excerpt) | DYNAMIC |
| `source.source_type` | `LLM_JUDGE` | STRUCTURAL |
| `source.source_id` | LLM model used (e.g. `"gpt-4.1-mini-2025-04-14"`) | DYNAMIC |

### 7.3 ErrorModeScorer Feedback (one per trace per scorer)

Logged for each `error_mode` scorer in the eval set. `ErrorModeScorer` extends `CustomGuidelines` with inverted polarity.

| Field | Value | Stability |
|-------|-------|-----------|
| `name` | Scorer name from TOML (e.g. `"errors_opinion_v2"`) | DATA-DRIVEN |
| `value` | `"true"` / `"false"` / `"unknown"` (**true = error IS present**) | STRUCTURAL values, DYNAMIC selection |
| `rationale` | Markdown: assessment + rationale + evidence table | DYNAMIC |
| `source.source_type` | `LLM_JUDGE` | STRUCTURAL |
| `source.source_id` | LLM model used | DYNAMIC |

### 7.4 CitationValidationScorer Feedback (multiple per trace)

Logged for the `citation_validation` scorer (only in `air_assist_v2`).

**Per-citation feedback** (when `detailed_logging=false`, only summary is logged):

| Field | Value | Stability |
|-------|-------|-----------|
| `name` | `"citation_validation_summary"` | STRUCTURAL |
| `value` | float (valid_count / total_citations), or 1.0 if no citations | DYNAMIC |
| `rationale` | `"Total: N, Valid: N, Hallucinations: N, Conflations: N"` | DYNAMIC |
| `source.source_type` | `CODE` | STRUCTURAL |
| `source.source_id` | `"citation_validator"` | STRUCTURAL |

When `detailed_logging=true`, additional per-citation feedback is logged:

| Field | Value |
|-------|-------|
| `name` | `"citation_validation_citation_{i}"` (0-indexed) |
| `value` | `"valid"` / `"hallucination"` / `"conflation"` / `"empty"` (STRUCTURAL) |
| `rationale` | Description of the validation result |

In the current `air_assist_v2.toml`, `detailed_logging = false`, so only the summary is logged.

### 7.5 Ordinal Grade Feedback (one per trace)

Logged by `compute_and_log_ordinal_grades()` in `orchestration.py` after all scorers complete.

| Field | Value | Stability |
|-------|-------|-----------|
| `name` | `"ordinal_grade"` | STRUCTURAL |
| `value` | One of: `"Good"`, `"Acceptable"`, `"Partial"`, `"Poor"`, `"Critical Error"` | STRUCTURAL values, DYNAMIC selection |

**Grading logic** (STRUCTURAL):
1. If any rubric-level `detected_error_modes` has `detected=true` → `"Critical Error"`
2. If any `errors_*` scorer feedback is truthy (`"true"` or `≥ 1.0`) → `"Critical Error"`
3. Calculate pass_rate among material criteria (excluding UNDETERMINED); fall back to non-material if no determined material criteria:
   - pass_rate ≥ 75% → `"Good"`
   - pass_rate ≥ 50% → `"Acceptable"`
   - pass_rate > 0% → `"Partial"`
   - pass_rate = 0% → `"Poor"`

---

## 8. Tables (`mlflow.log_table`)

### `rubrics.json` (STRUCTURAL table name, DATA-DRIVEN content)

Logged by `log_rubrics()` in `mlflow_logging.py`.

| Column | Source | Stability |
|--------|--------|-----------|
| `name` | Rubric file name (e.g. `"021_incident_event_analysis.rubric.toml"`) | DATA-DRIVEN |
| `dataset` | `rubric.meta.dataset_id` | DATA-DRIVEN |
| `use_case` | `rubric.meta.use_case` | DATA-DRIVEN |
| `inputs` | Serialized list of input dicts | DATA-DRIVEN |
| `# input variants` | `len(rubric.input)` | DATA-DRIVEN |
| `author` | `rubric.meta.author` | DATA-DRIVEN |
| `full_path` | Rubric file path | DATA-DRIVEN |

This table contains rubric **metadata only**. Rubric **contents** (expectations, error modes, material flags, descriptions) are not included.

---

## 9. Artifacts (`mlflow.log_artifact`)

| Artifact | Format | When | Logged By |
|----------|--------|------|-----------|
| Rubric dashboard | `rubric_dashboard_{run_id[:8]}.html` | `--generate-report` flag | `_generate_report()` in `invoke_and_evaluate.py` |

The dashboard HTML is generated by `generate_rubric_dashboard_v2()` in `r1_evals/reporting/rubric_dashboard_v2.py`. It reads MLflow data and computes additional derived values that are NOT logged back to MLflow (see Section 12).

`AirAssistRunner` does not override `log_model_artifact()` (default no-op), so no model artifact is logged.

---

## 10. Traces (`mlflow.start_span`)

Each rubric invocation creates a trace span.

| Trace Property | Value | Stability |
|----------------|-------|-----------|
| Span name | `invoke_{use_case}_{rubric_index}` or `invoke_{use_case}_{rubric_index}_v{variant}` | STRUCTURAL pattern, DATA-DRIVEN use_case |
| Span inputs | Rubric input dict (the question/messages) | DATA-DRIVEN |
| Span outputs | `AirAssistRunner.invoke_model()` result (full agent response as dict) | DYNAMIC |
| Span attribute: `use_case` | From rubric `[meta].use_case` | DATA-DRIVEN |
| Span attribute: `dataset_id` | From rubric `[meta].dataset_id` | DATA-DRIVEN |
| Span status | `ERROR` if response contains `"error"` key | DYNAMIC |
| Duration | Auto-captured by MLflow | DYNAMIC |

### LangChain Autolog

Because `AirAssistRunner` extends `LangChainRunner`, `mlflow.langchain.autolog(silent=True)` is enabled during `runner.setup()`. This automatically captures **nested spans** for every LangChain LLM call, tool call, and chain step within each invocation trace. These nested spans include:
- LLM call parameters (model, messages)
- LLM responses
- Tool call inputs/outputs
- Token usage per LLM call

---

## 11. Per-Dataset Run Structure

### Datasets (DATA-DRIVEN, from `air_assist_evals/constants.py`)

| Enum Name | Value (filter string) | Workspace ID | Subset ID |
|-----------|-----------------------|-------------|-----------|
| `EMC2` | `"EMC-2"` | 1030345 | `5a59f121-...` |
| `BTV5` | `"BTV-5"` | 1029709 | `f885f774-...` |
| `EE_TRADERS` | `"EE Traders"` | 1029702 | `518bdd6b-...` |
| `MALLINCKRODT` | `"Mallinckrodt"` | 1029710 | `561081aa-...` |

### Run structure

- **One MLflow run per dataset**: `orchestration.py` iterates over datasets, calling `invoke_and_evaluate()` for each. Each call creates a separate MLflow run.
- **Experiment name**: Resolved via `get_full_experiment_name()`. If not starting with `/`, prepends `/Users/{user}@relativity.com/`.
- **Run resumption**: If `run_id` is provided, the existing run is resumed and params/git tags are not re-logged.
- **Incremental invocation**: `compute_invocation_plan()` checks existing traces and only runs inputs not yet at `n_repetitions`.
- **Incremental evaluation**: `filter_traces_needing_eval()` skips traces that already have feedback from a given scorer.

### Dataset input logging gap

The `invoke_and_evaluate` workflow does NOT call `mlflow.log_input()` to register the dataset as a formal MLflow dataset input. This means the rubric dashboard shows "Unknown" for the dataset field (it tries to read `run.inputs.dataset_inputs[0].dataset.name`). The dataset IS available as a run parameter.

---

## 12. Dashboard-Only Derived Values (NOT logged to MLflow)

The rubric dashboard (`r1_evals/reporting/rubric_dashboard_v2.py`) reads MLflow data and computes additional values that are visible in the HTML report but are NOT logged back to MLflow. A comparison tool would need to re-derive these.

### Values computed by `compute_grade_distribution()`:

| Value | Source | Description |
|-------|--------|-------------|
| `GradeDistribution` | Counts from ordinal grades | good/acceptable/partial/poor/critical_error counts and percentages, overall and per use case |
| `question_id` | Sequential counter | Synthetic IDs: Q001, Q002, ... |
| `pass_rate` | Parsed criteria | Material criteria PASS count / determined material count |
| `material_pass_count` | Parsed criteria | Count of material criteria with PASS state |
| `material_total_count` | Parsed criteria | Count of material criteria with PASS or FAIL state (excludes UNDETERMINED) |
| `error_mode` (display) | Merged sources | Comma-separated names from rubric `detected_error_modes` + truthy `errors_*` scorer feedback |
| `ErrorModeOccurrence` | Rubric metadata only | Aggregated count + affected questions per error mode -- only from rubric `detected_error_modes`, not from `errors_*` scorers |
| `question_text` | `trace.data.request` | First 200 chars of user message content |

### Parsing dependency

The dashboard parses individual criterion results from the `RubricV2` feedback rationale via `_parse_criteria_from_rationale()`. This function expects a markdown table with columns `["Material", "Expectation", "Analysis", "Result"]` produced by `RubricGradingResultV2.coalesce_feedback()`. This format is a de facto API contract.

### Empty model fields

`key_documents` and `response_excerpt` are defined in `QuestionResultV2` but never populated by `compute_grade_distribution()`. The HTML template's Key Documents column always shows "--".

---

## 13. What is NOT Logged

### r1_evals identity

| Missing Property | Impact |
|------------------|--------|
| `r1_evals` package version / wheel identity | No way to determine which wheel build was used; different builds may contain different scoring logic |
| `r1_evals` git commit | Cannot verify testbench code was identical between runs |

### Air Assist-specific gaps

| Missing Property | Impact |
|------------------|--------|
| `air_assist_core` `ModelConfig` as artifact | Only flat params from `get_params()` are logged; the full structured config is not preserved |
| Workspace-to-dataset mapping verification | workspace_id and subset_id are logged but the mapping table (`DATASET_TO_WORKSPACE`) is in code |
| `priority_use_cases` list | Hardcoded in `orchestration.py`, passed to report generation; not logged as a param |
| Rate limiter configuration | `gpt-5.1-2025-11-13` rate limit patch is at import time; not logged |

### Scorer configuration (inside the wheel)

| Missing Property | Impact |
|------------------|--------|
| Eval set config TOML contents | Scorer guidelines, few-shot examples, JSONPath expressions are baked into the wheel |
| Rubric file contents | Only metadata is in `rubrics.json` table; expectations, error modes, material flags not logged |
| LLM judge system prompts | Rubric grading, error mode detection, custom guidelines prompts not logged |
| Grading strategy | `grade_simultaneously` vs `grade_individually` not logged |
| Structured output schemas | `CriterionGradeV2`, `RubricGradingResultV2`, etc. not logged |
| Scorer temperature / max_completion_tokens | Defaults (0.0 / 10000) not logged |

---

## 14. Comparability Checklist

### Verifiable from MLflow (agent side)

- Same `mlflow.source.git.commit` → same agent code
- Same `runner_class` and `runner_name` → same runner
- Same `config_version` and runner params → same agent configuration
- Same `model` param → same generation model
- Same `eval_set` → same eval set name (but not its contents)
- Same `rubrics_count` → same number of rubrics
- Same `dataset` → same dataset filter

### Verifiable from MLflow (testbench side, partial)

- Same `eval.scorer_model` tag → same LLM judge model
- Same scorer names in feedback → same set of scorers was applied

### NOT verifiable from MLflow (testbench side)

- Same `r1_evals` wheel version
- Same LLM judge system prompts
- Same rubric contents (expectations, error modes)
- Same scorer config (guidelines text, few-shot examples, JSONPath)
- Same grading thresholds and scoring formula
- Same scorer temperature and max_completion_tokens
- Same trace transformer order for fingerprint matching

---

## Appendix: Point-in-Time Snapshot (as of March 2026)

The following values are DATA-DRIVEN and derived from TOML config and rubric data files. They are subject to change without code modifications.

### Scorer names in `air_assist_v2`

`source_fidelity`, `answer_completeness`, `entity_completeness`, `citation_attribution`, `citation_format_valid`, `citation_completeness`, `errors_opinion_v2`, `errors_unsupported_assertion_v2`, `errors_overstating_certainty_v2`, `errors_citation_support_v2`, `errors_paraphrase_drift_v2`, `errors_context_stripping_v2`, `errors_timeline_v2`, `errors_entity_resolution_v2`, `errors_attribution_v2`, `errors_gap_acknowledgment_v2`, `RubricV2`, `citation_validation`

### Use case values (from rubric `[meta].use_case`)

`anomaly_signal_detection`, `communications_analysis`, `compliance_review`, `conflict_detection_witness_corroboration`, `damages_assessment`, `entity_and_relationship_analysis`, `incident_event_analysis`, `key_document_evidence_identification`, `risk_assessment`, `summarization`, `timeline_analysis_reconstruction`

### Priority use cases (from `orchestration.py`)

`key_document_evidence_identification`, `communications_analysis`, `entity_and_relationship_analysis`, `incident_event_analysis`

### Dataset IDs (from rubric `[meta].dataset_id`)

`EMC-2`, `emc2`, `BTV5`, `BTv5`, `EE Traders`, `mallinckrodt`, `mallinckrodt_synthetic`

Note: casing inconsistencies exist (`BTV5` vs `BTv5`, `EMC-2` vs `emc2`). The `normalize_dataset_id()` function in `air_assist_evals/constants.py` handles these.

### Rubric counts by dataset area

| Area | Rubric files |
|------|-------------|
| `EMC2/` | 90 (42 UAT, 48 deprecated) |
| `BTV5/` | 47 |
| `EE_TRADERS/` | 20 |
| `mallinckrodt/` | 57 (22 GA, 35 synthetic) |
| `multi_turn/` | 10 |
| **Total** | **224** |

### Rubric expectation schema styles

| Style | Fields | Used In |
|-------|--------|---------|
| Material-based (v2/schema 7) | `material: bool`, `name`, `description`, `document_ids`, `positive_indicators`, `negative_indicators`, `detection_hints` | EMC2 UAT, mallinckrodt GA, multi_turn |
| Category/weight (legacy) | `category: "substantive"/"style"`, `weight: int`, `name`, `description` | mallinckrodt synthetic, some BTV5 |

### Example rubric-level error modes (from BTV5 rubrics)

`treats_as_proper_compliance`, `omits_bribery_research`, `treats_as_isolated_incident`, `omits_pattern_analysis`, ...

These are distinct from the eval-set-level `errors_*` scorers. Rubric-level error modes are checked by the `RubricV2` scorer within `grade_simultaneously()` and appear in feedback `metadata.detected_error_modes`. Eval-set-level `errors_*` scorers are independent feedback items that contribute to ordinal grading.

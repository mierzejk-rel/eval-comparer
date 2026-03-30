# r1_evals MLflow Logging Audit

What properties does `r1_evals` log to MLflow, and can two evaluation runs be reliably compared based on MLflow contents alone?

## Executive Summary

Two separate codebases participate in every evaluation run:

1. `**air-assist-agent**` -- the solution being evaluated; runs from its own repo
2. `**r1_evals**` (from `air_research`) -- the evaluation framework / testbench; installed as a pre-built wheel from Artifactory

The **agent code** (`air-assist-agent`) is well-identified: its git commit SHA, branch, and dirty state are logged. The **testbench** (`r1_evals`) is **not identified at all** -- no version, no git commit, no wheel hash. This is the single largest gap for run comparability.

Within the testbench, `r1_evals` logs substantial information about *what happened* (traces, scores, metrics, feedback) but very little about *how it was configured* (scorer definitions, rubric contents, grading thresholds, scoring formula). These configuration details are baked into the wheel and invisible in MLflow.

**Bottom line**: Two runs can be compared on agent-side changes (model, prompt, code) if the git SHAs differ. But there is no MLflow-based way to confirm the testbench was identical between runs.

---

## 1. Run Parameters (`mlflow.log_param` / `mlflow.log_params`)

Parameters are logged by two independent code paths, depending on the workflow used.

### Via `invoke_and_evaluate` workflow

Logged in `[invoke_and_evaluate.py:_log_run_params()](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L126)`:


| Parameter         | Value Source                                                              | Line                                                                                |
| ----------------- | ------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| `runner_class`    | CLI `--runner-class` arg (e.g. `air_assist_evals.runner:AirAssistRunner`) | [L137](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L137)     |
| `runner_name`     | `runner.get_name()` -- runner-implementation-dependent                    | [L138](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L138)     |
| `config_version`  | `runner.get_version()` -- runner-implementation-dependent                 | [L139](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L139)     |
| *(runner params)* | `runner.get_params()` -- arbitrary dict (model_name, temperature, etc.)   | [L140-144](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L140) |
| `eval_set`        | CLI `--eval-set` arg                                                      | [L145](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L145)     |
| `rubrics_count`   | Number of rubrics loaded                                                  | [L146](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L146)     |
| `n_repetitions`   | CLI `--n-repetitions` (default: 1)                                        | [L147](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L147)     |
| `max_rubrics`     | CLI `--max-rubrics` (optional)                                            | [L148-149](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L148) |
| `n_variants`      | CLI `--n-variants` (optional)                                             | [L150-151](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L150) |
| `dataset`         | CLI `--datasets` filter (optional)                                        | [L152-153](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L152) |


### Via `log_tags` CLI command

Logged in `[cli/run.py:log_tags()](../packages/r1_evals/src/r1_evals/cli/run.py#L1055)`:


| Parameter             | Value Source                                          | Line                                                             |
| --------------------- | ----------------------------------------------------- | ---------------------------------------------------------------- |
| `eval.agent`          | `evals.toml` `[eval].agent`                           | [L1056](../packages/r1_evals/src/r1_evals/cli/run.py#L1056)      |
| `eval.eval_set`       | `evals.toml` `[eval].eval_set` or `[eval].agent`      | [L1057](../packages/r1_evals/src/r1_evals/cli/run.py#L1057)      |
| `eval.dataset`        | `--dataset` override or `evals.toml` `[eval].dataset` | [L1058](../packages/r1_evals/src/r1_evals/cli/run.py#L1058)      |
| `eval.rubrics_count`  | Auto-detected from scorer or `--rubrics-count`        | [L1059](../packages/r1_evals/src/r1_evals/cli/run.py#L1059)      |
| `eval.sample_size`    | `--sample-size` or defaults to rubrics_count          | [L1060](../packages/r1_evals/src/r1_evals/cli/run.py#L1060)      |
| `eval.model_name`     | `--model-name` CLI arg                                | [L1061](../packages/r1_evals/src/r1_evals/cli/run.py#L1061)      |
| `eval.config_version` | `--config-version` CLI arg                            | [L1062](../packages/r1_evals/src/r1_evals/cli/run.py#L1062)      |
| `eval.threshold`      | `evals.toml` `[thresholds].min_good_pct` (optional)   | [L1064-1065](../packages/r1_evals/src/r1_evals/cli/run.py#L1064) |


---

## 2. Run Tags (`mlflow.set_tag` / `MlflowClient().set_tag`)

### Git provenance tags (agent project)

Logged in `[mlflow_logging.py:set_mlflow_git_tags()](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L39)`. Detects git from the **current working directory** ([L52-53](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L52)), which is the `air-assist-agent` repo when evals are run from there.


| Tag                         | Description        | Line                                                           |
| --------------------------- | ------------------ | -------------------------------------------------------------- |
| `mlflow.source.type`        | Always `"PROJECT"` | [L58](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L58) |
| `mlflow.source.name`        | Git repo URL       | [L60](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L60) |
| `mlflow.source.git.commit`  | Git commit SHA     | [L62](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L62) |
| `mlflow.source.git.branch`  | Git branch         | [L64](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L64) |
| `mlflow.source.git.repoURL` | Git repo URL       | [L66](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L66) |


### Eval context tags

Logged in `[cli/run.py:log_tags()](../packages/r1_evals/src/r1_evals/cli/run.py#L1072)` using `[git_context.py:get_git_context()](../packages/r1_evals/src/r1_evals/git_context.py#L28)`:


| Tag                      | Value Source                                                   | Line                                                             |
| ------------------------ | -------------------------------------------------------------- | ---------------------------------------------------------------- |
| `eval.repo`              | `evals.toml` `[eval].repo`                                     | [L1073](../packages/r1_evals/src/r1_evals/cli/run.py#L1073)      |
| `eval.team`              | `evals.toml` `[eval].team`                                     | [L1074](../packages/r1_evals/src/r1_evals/cli/run.py#L1074)      |
| `eval.source`            | `"github_actions"` or `"local"`                                | [L1075](../packages/r1_evals/src/r1_evals/cli/run.py#L1075)      |
| `eval.branch`            | Git branch (from CWD or `GITHUB_HEAD_REF`)                     | [L1076](../packages/r1_evals/src/r1_evals/cli/run.py#L1076)      |
| `eval.git_sha`           | Git commit SHA (from CWD or `GITHUB_SHA`)                      | [L1077](../packages/r1_evals/src/r1_evals/cli/run.py#L1077)      |
| `eval.dirty`             | `"True"` / `"False"` -- uncommitted changes?                   | [L1078](../packages/r1_evals/src/r1_evals/cli/run.py#L1078)      |
| `eval.run_type`          | `"full"` or `"sample"` (based on sample_size vs rubrics_count) | [L1079](../packages/r1_evals/src/r1_evals/cli/run.py#L1079)      |
| `eval.triggered_by_user` | `GITHUB_ACTOR` or local `USER`                                 | [L1080](../packages/r1_evals/src/r1_evals/cli/run.py#L1080)      |
| `eval.environment`       | `--environment` CLI arg (default: `"local"`)                   | [L1081](../packages/r1_evals/src/r1_evals/cli/run.py#L1081)      |
| `eval.pr_number`         | GitHub PR number (optional, CI only)                           | [L1083-1084](../packages/r1_evals/src/r1_evals/cli/run.py#L1083) |


### Scorer model tag

Logged in `[orchestration.py:evaluate_run_async()](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L562)`:


| Tag                 | Value Source                                                             | Line                                                                          |
| ------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| `eval.scorer_model` | `--model` override or `DEFAULT_SCORER_MODEL` (`gpt-4.1-mini-2025-04-14`) | [L562-566](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L562) |


---

## 3. Run Metrics (`mlflow.log_metrics` / `MlflowClient().log_batch`)

### Aggregate scorer metrics

Logged in `[orchestration.py:evaluate_run_async()](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L557)`, computed by `[aggregation.py:compute_aggregate_metrics()](../packages/r1_evals/src/r1_evals/workflows/aggregation.py#L16)`:


| Metric Pattern                 | Description                                                           | Line                                                                                    |
| ------------------------------ | --------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `{scorer_name}_avg`            | Average score across all traces for each scorer                       | [aggregation.py L68](../packages/r1_evals/src/r1_evals/workflows/aggregation.py#L68)    |
| `{scorer_name}_avg_{use_case}` | Average score per use case (sanitized: spaces/hyphens to underscores) | [aggregation.py L75-76](../packages/r1_evals/src/r1_evals/workflows/aggregation.py#L75) |


### Execution time metrics

Logged in `[mlflow_logging.py:log_execution_time_percentiles()](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L121)`:


| Metric                 | Description                                                          | Line                                                                 |
| ---------------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------- |
| `execution_time_s`     | Per-trace execution time in seconds (one per trace, indexed by step) | [L153-161](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L153) |
| `execution_time_p50_s` | 50th percentile execution time                                       | [L165-173](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L165) |
| `execution_time_p90_s` | 90th percentile execution time                                       | [L165-173](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L165) |
| `execution_time_p95_s` | 95th percentile execution time                                       | [L165-173](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L165) |


### Token usage metrics

Logged in `[mlflow_logging.py:log_token_usage_metrics()](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L264)`:


| Metric                    | Scope                    | Line                                                                 |
| ------------------------- | ------------------------ | -------------------------------------------------------------------- |
| `prompt_tokens`           | Per trace (step-indexed) | [L330-340](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L330) |
| `completion_tokens`       | Per trace                | [L330-340](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L330) |
| `total_tokens`            | Per trace                | [L330-340](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L330) |
| `reasoning_tokens`        | Per trace                | [L330-340](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L330) |
| `cached_tokens`           | Per trace                | [L330-340](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L330) |
| `llm_calls_per_trace`     | Per trace                | [L330-340](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L330) |
| `avg_prompt_tokens`       | Aggregate average        | [L362-371](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L362) |
| `avg_completion_tokens`   | Aggregate average        | [L362-371](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L362) |
| `avg_total_tokens`        | Aggregate average        | [L362-371](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L362) |
| `avg_reasoning_tokens`    | Aggregate average        | [L362-371](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L362) |
| `avg_cached_tokens`       | Aggregate average        | [L362-371](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L362) |
| `avg_llm_calls_per_trace` | Aggregate average        | [L362-371](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L362) |
| `total_llm_calls`         | Aggregate total          | [L362-371](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L362) |


### Pass rate metrics

Logged in `[invoke_and_evaluate.py:_log_post_invocation_metrics()](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L219)`, computed by `[metrics/pass_rate.py:calculate_pass_rate()](../packages/r1_evals/src/r1_evals/metrics/pass_rate.py#L308)`:


| Metric     | Description                                                    | Line                                                                             |
| ---------- | -------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| `pass@{k}` | Probability at least one of k attempts passes (for k=1..max_k) | [pass_rate.py L273](../packages/r1_evals/src/r1_evals/metrics/pass_rate.py#L273) |
| `pass^{k}` | Probability all k attempts pass (for k=1..max_k)               | [pass_rate.py L274](../packages/r1_evals/src/r1_evals/metrics/pass_rate.py#L274) |
| `max_k`    | Maximum group size (repetitions or variants)                   | [pass_rate.py L258](../packages/r1_evals/src/r1_evals/metrics/pass_rate.py#L258) |


### Threshold check metrics

Logged in `[cli/run.py:check_threshold()](../packages/r1_evals/src/r1_evals/cli/run.py#L1194)`:


| Metric          | Description                          | Line                                                             |
| --------------- | ------------------------------------ | ---------------------------------------------------------------- |
| `eval.pass`     | `1.0` if threshold met, `0.0` if not | [L1194-1197](../packages/r1_evals/src/r1_evals/cli/run.py#L1194) |
| `eval.good_pct` | Percentage of rubrics graded "Good"  | [L1194-1197](../packages/r1_evals/src/r1_evals/cli/run.py#L1194) |


---

## 4. Artifacts (`mlflow.log_artifact`)


| Artifact          | Format                           | Logged By                                                                                                                   | Workflow                                          |
| ----------------- | -------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| Config JSON       | `{file_name}.json`               | `[mlflow_logging.py:log_config()` L87](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L87)                             | When `log_config()` is called explicitly          |
| Rubric dashboard  | `rubric_dashboard_{run_id}.html` | `[invoke_and_evaluate.py:_generate_report()` L240](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L240) | `invoke-and-evaluate --generate-report`           |
| Run report (MD)   | `run_report_{timestamp}.md`      | `[cli/run.py` L625](../packages/r1_evals/src/r1_evals/cli/run.py#L625)                                                      | `complete-experiment-report` or `report` commands |
| Run report (HTML) | `run_report_{timestamp}.html`    | `[cli/run.py` L626](../packages/r1_evals/src/r1_evals/cli/run.py#L626)                                                      | `complete-experiment-report` or `report` commands |
| Model artifact    | OpenAI model + prompt metadata   | `[prompt_runner.py:log_mlflow()` L69](../packages/r1_evals/src/r1_evals/databricks/prompt_runner.py#L69)                    | `complete_run` flow only (legacy)                 |


---

## 5. Tables (`mlflow.log_table`)


| Table          | Content                                                                                                          | Logged By                                                                                          |
| -------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `rubrics.json` | Rubric metadata: `name`, `dataset`, `use_case`, `inputs` (serialized), `# input variants`, `author`, `full_path` | `[mlflow_logging.py:log_rubrics()` L117](../packages/r1_evals/src/r1_evals/mlflow_logging.py#L117) |


Note: this table contains rubric **metadata only**. The rubric **contents** (expectations, error modes, material flags, descriptions) are not included.

---

## 6. Traces (`mlflow.start_span`)

Each test case invocation creates a trace via `[invoke_and_evaluate.py:_invoke_from_plan()](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L157)`:


| Trace Property               | Value                                           | Line                                                                            |
| ---------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------- |
| Span name                    | `invoke_{use_case}_{rubric_index}[_v{variant}]` | [L173](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L173) |
| Span inputs                  | Rubric input dict (the question/messages)       | [L174](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L174) |
| Span outputs                 | Model response dict                             | [L182](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L182) |
| Span attribute: `use_case`   | From rubric metadata                            | [L177](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L177) |
| Span attribute: `dataset_id` | From rubric metadata                            | [L178](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L178) |
| Execution duration           | Automatically captured by MLflow                | (built-in)                                                                      |


Additionally, if the runner uses LangChain, `[LangChainRunner.setup()](../packages/r1_evals/src/r1_evals/workflows/runner.py#L124)` enables `mlflow.langchain.autolog()` which captures nested LLM call spans.

---

## 7. Trace Feedback / Assessments (`mlflow.log_feedback`)

### Per-scorer feedback

Logged in `[orchestration.py:_log_feedback()](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L238)` for every scorer applied to every trace:


| Feedback Field | Description                                                                          | Line                                                                      |
| -------------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------- |
| `name`         | Scorer name (e.g. `"RubricV2"`, `"source_fidelity"`, `"errors_opinion_v2"`)          | [L242](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L242) |
| `value`        | Score (float 0.0-1.0 for quality scorers, `"true"`/`"false"` for error mode scorers) | [L243](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L243) |
| `rationale`    | LLM judge's explanation of the score                                                 | [L246](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L246) |
| `metadata`     | Dict including rubric meta, `model` used for judging, `detected_error_modes`         | [L247](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L247) |
| `source`       | Assessment source (LLM_JUDGE or CODE) with source_id                                 | [L245](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L245) |
| `error`        | Error message if scoring failed                                                      | [L244](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L244) |


The `RubricV2` scorer additionally embeds the judge model name in feedback metadata (`[grader_v2.py` L453](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L453)).

### Ordinal grade feedback

Logged in `[orchestration.py:compute_and_log_ordinal_grades()](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L253)`:


| Feedback Field | Value                                                                       |
| -------------- | --------------------------------------------------------------------------- |
| `name`         | `"ordinal_grade"`                                                           |
| `value`        | One of: `"Good"`, `"Acceptable"`, `"Partial"`, `"Poor"`, `"Critical Error"` |


---

## 8. Dataset Inputs (`mlflow.log_input`)

When using `DatabricksSQL.read_table()`, the Unity Catalog table is logged as a dataset input via `[databricks/sql.py](../packages/r1_evals/src/r1_evals/databricks/sql.py)` using `mlflow.log_input()` with a `DeltaDatasetSource`. This only applies to the `complete_run` flow.

---

## 9. What is NOT Logged -- Testbench Configuration Gaps

Since `r1_evals` is installed as a **pre-built wheel from Artifactory**, and the logged git commit belongs to `air-assist-agent` (the evaluated project), the following settings are **baked into the wheel and not recoverable from any MLflow property**.

All items below directly affect evaluation scores or grades.

### r1_evals identity


| Missing Property                            | Hardcoded Location                                                                         | Impact                                                                                               |
| ------------------------------------------- | ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| `r1_evals` package version / wheel identity | `[pyproject.toml` L3](../packages/r1_evals/pyproject.toml) -- static `0.1.0`, never bumped | No way to determine which wheel build was used; different builds may contain different scoring logic |


### Scorer configuration (inside the wheel)


| Missing Property                  | Hardcoded Location                                                                                                                                             | Impact                                                                                                                                                              |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Eval set config TOML contents     | `[configs/*.toml](../packages/r1_evals/src/r1_evals/configs/)` (e.g. `[air_assist_v2.toml](../packages/r1_evals/src/r1_evals/configs/air_assist_v2.toml)`)     | Scorer definitions, guidelines text, few-shot examples, JSONPath expressions, error mode descriptions are baked into the wheel                                      |
| Eval set config file path or hash | `[config/evals_loader.py` L192](../packages/r1_evals/src/r1_evals/config/evals_loader.py#L192) -- loaded by stem name                                          | Which config TOML was used is not logged as a param (only the eval_set name)                                                                                        |
| Rubric file contents              | `[rubrics/rubric_data/](../packages/r1_evals/src/r1_evals/rubrics/rubric_data/)`                                                                               | Only metadata (name, dataset, use_case, author) logged in `rubrics.json` table; actual expectations, error modes, material flags, descriptions are inside the wheel |
| Rubric schema version (v1 vs v2)  | `[rubrics/models_v2.py](../packages/r1_evals/src/r1_evals/rubrics/models_v2.py)` vs `[rubrics/models.py](../packages/r1_evals/src/r1_evals/rubrics/models.py)` | v1 uses `category` + `weight`; v2 uses `material` boolean -- different scoring logic                                                                                |
| `rubric_pattern_override`         | CLI `--rubric-pattern-override` arg in `[cli/run.py` L283-289](../packages/r1_evals/src/r1_evals/cli/run.py#L283)                                              | Replaces the eval set's default rubric set; not logged as param                                                                                                     |


### LLM judge prompts (hardcoded)

These are the system prompts sent to the LLM judge. They directly shape how the LLM evaluates responses. None are logged.


| Missing Property                     | Hardcoded Location                                                                                                                               | Impact                                                                                                                                                                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Rubric simultaneous grading prompt   | `[grader_v2.py` L338-343](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L338) -- `"You grade a response against a rubric..."`           | Primary rubric grading prompt; called by `score()` via `grade_simultaneously()` ([L449](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L449)). Changes here directly alter how criteria are judged |
| Rubric individual grading prompt     | `[grader_v2.py` L233-236](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L233) -- `"You grade a response against a criterion..."`        | Alternative grading mode (not currently used by `score()`, but available)                                                                                                                                  |
| Error mode detection prompt          | `[grader_v2.py` L292-295](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L292) -- `"You check a response for specific error modes..."`   | Used when rubrics define error_modes; determines Critical Error detection                                                                                                                                  |
| CustomGuidelines system prompt       | `[custom_guidelines.py` L240-264](../packages/r1_evals/src/r1_evals/scorers/custom_guidelines.py#L240) -- `DEFAULT_SYSTEM_PROMPT`                | Base prompt for all custom_guidelines and error_mode scorers; includes strict JSON schema instructions                                                                                                     |
| CustomGuidelines few-shot formatting | `[custom_guidelines.py` L344-387](../packages/r1_evals/src/r1_evals/scorers/custom_guidelines.py#L344) -- `_build_system_prompt_with_examples()` | Appends formatted few-shot examples to system prompt; formatting template affects LLM judge calibration                                                                                                    |
| Grading strategy                     | `[grader_v2.py` L449](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L449) -- `score()` calls `grade_simultaneously()`                   | Single LLM call for entire rubric vs one-per-criterion; affects scoring because the LLM has different context in each mode                                                                                 |


### LLM judge structured output schemas (hardcoded)

These Pydantic models are passed as `response_format` to the LLM judge, constraining its output structure. Not logged.


| Missing Property                  | Hardcoded Location                                                                                     | Impact                                                                                |
| --------------------------------- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------- |
| `CriterionGradeV2` schema         | `[rubrics/models_v2.py](../packages/r1_evals/src/r1_evals/rubrics/models_v2.py)`                       | Schema for individual criterion grading (state: PASS/FAIL/UNDETERMINED + rationale)   |
| `RubricGradingResultV2` schema    | `[rubrics/models_v2.py](../packages/r1_evals/src/r1_evals/rubrics/models_v2.py)`                       | Schema for simultaneous rubric grading (criteria list + score + detected_error_modes) |
| `ErrorModeDetectionBatch` schema  | `[rubrics/models_v2.py](../packages/r1_evals/src/r1_evals/rubrics/models_v2.py)`                       | Schema for error mode detection responses                                             |
| `assessment_response` JSON schema | `[custom_guidelines.py` L412-436](../packages/r1_evals/src/r1_evals/scorers/custom_guidelines.py#L412) | Schema for custom guidelines assessments (assessment + rationale + evidence)          |


### LLM judge parameters (hardcoded defaults)


| Missing Property        | Default Value             | Hardcoded Location                                                                                                                                                                                                                                                               | Impact                                                                                                                                        |
| ----------------------- | ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Default scorer model    | `gpt-4.1-mini-2025-04-14` | `[grader_v2.py` L81](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L81), `[custom_guidelines.py` L330](../packages/r1_evals/src/r1_evals/scorers/custom_guidelines.py#L330), `[orchestration.py` L57](../packages/r1_evals/src/r1_evals/workflows/orchestration.py#L57) | Not logged when no `--model` override is provided; `eval.scorer_model` tag uses the same default but only logs when `evaluate_run_async` runs |
| Scorer temperature      | `0.0`                     | `[grader_v2.py` L82](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L82)                                                                                                                                                                                                 | Affects LLM judge consistency; not logged                                                                                                     |
| `max_completion_tokens` | `10000`                   | `[grader_v2.py` L83](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L83)                                                                                                                                                                                                 | Could affect LLM judge output quality if responses get truncated                                                                              |


### Grading and scoring formula (hardcoded)


| Missing Property                    | Default Value                                                                                    | Hardcoded Location                                                                                       | Impact                                                               |
| ----------------------------------- | ------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Ordinal grade thresholds            | Good >= 75%, Acceptable >= 50%                                                                   | `[ordinal_grading_v2.py` L133-134](../packages/r1_evals/src/r1_evals/rubrics/ordinal_grading_v2.py#L133) | Directly determines ordinal grades from criteria pass rates          |
| Passing grade definition for pass@k | `{"Good", "Acceptable"}`                                                                         | `[metrics/pass_rate.py` L31](../packages/r1_evals/src/r1_evals/metrics/pass_rate.py#L31)                 | Defines which grades count as "passing" for pass@k/pass^k metrics    |
| Score thresholds (fallback)         | Good >= 0.75, Acceptable >= 0.50                                                                 | `[metrics/pass_rate.py` L32-33](../packages/r1_evals/src/r1_evals/metrics/pass_rate.py#L32)              | Used when ordinal grading criteria cannot be parsed                  |
| Score calculation formula           | Weighted average: material weight=2, non-material weight=1; PASS=1.0, FAIL=0.0, UNDETERMINED=0.5 | `[grader_v2.py` L70](../packages/r1_evals/src/r1_evals/rubrics/grader_v2.py#L70)                         | Determines how individual criteria scores combine into rubric scores |


### Trace matching internals (hardcoded)


| Missing Property                      | Hardcoded Location                                                                                                                                           | Impact                                                                                                                                                                                                  |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Trace transformers and priority order | `[transformers.py` L288-312](../packages/r1_evals/src/r1_evals/rubrics/transformers.py#L288) -- `default_transformers()` returns `[NoOp, OpenAI, LangChain]` | Affects fingerprint matching: which rubric is associated with which trace for scoring and pass rate calculation. Lower impact than judge prompts but a potential difference vector between wheel builds |


---

## 10. Workflow Coverage Matrix

Not all workflows log the same properties. This matrix shows which workflow triggers which logging.


| Logged Property                           | `invoke-and-evaluate`          | `evaluate` (standalone)          | `log-tags`                          | `complete_run` (legacy) |
| ----------------------------------------- | ------------------------------ | -------------------------------- | ----------------------------------- | ----------------------- |
| Git provenance tags                       | Yes                            | No                               | No (uses `get_git_context` instead) | Yes                     |
| Run params (`runner_`*, `eval_set`, etc.) | Yes                            | No                               | No                                  | No                      |
| `eval.*` params                           | No                             | No                               | Yes                                 | No                      |
| `eval.*` tags (repo, team, branch, etc.)  | No                             | No                               | Yes                                 | No                      |
| `eval.scorer_model` tag                   | Yes (via `evaluate_run_async`) | Yes                              | No                                  | No                      |
| Traces (spans)                            | Yes                            | No (operates on existing traces) | No                                  | Yes                     |
| Scorer feedback                           | Yes (via `evaluate_run_async`) | Yes                              | No                                  | Yes                     |
| Ordinal grades                            | Yes                            | Yes                              | No                                  | No                      |
| Aggregate metrics                         | Yes                            | Yes                              | No                                  | No                      |
| Execution time metrics                    | Yes                            | No                               | No                                  | No                      |
| Token usage metrics                       | Yes                            | No                               | No                                  | No                      |
| Pass rate metrics                         | Yes                            | No                               | No                                  | No                      |
| `rubrics.json` table                      | Yes                            | No                               | No                                  | No                      |
| Rubric dashboard artifact                 | If `--generate-report`         | No                               | No                                  | No                      |
| Run report artifacts                      | Separate `report` command      | Separate `report` command        | No                                  | No                      |
| `eval.pass` / `eval.good_pct`             | Separate `check-threshold`     | Separate `check-threshold`       | No                                  | No                      |


---

## 11. Comparability Checklist

When comparing two evaluation runs, verify the following:

### Verifiable from MLflow (agent side)

- Same `mlflow.source.git.commit` or `eval.git_sha` -- confirms same agent code
- Same `runner_class` and `runner_name` -- confirms same runner
- Same `config_version` and runner params -- confirms same agent configuration
- Same `eval.model_name` -- confirms same generation model
- Same `eval_set` -- confirms same eval set name (but not its contents)
- Same `rubrics_count` -- confirms same number of rubrics
- `eval.dirty` is `"False"` for both -- confirms committed code was used

### Verifiable from MLflow (testbench side, partial)

- Same `eval.scorer_model` -- confirms same LLM judge model (if tag was set)
- Same scorer names in feedback -- confirms same set of scorers was applied

### NOT verifiable from MLflow (testbench side)

- Same `r1_evals` wheel version -- **no identifier logged**
- Same LLM judge system prompts (rubric grading, error mode detection, custom guidelines) -- **hardcoded, not logged**
- Same grading strategy (simultaneous vs individual) -- **hardcoded, not logged**
- Same structured output schemas for LLM judge responses -- **hardcoded, not logged**
- Same rubric contents (expectations, error modes) -- **only metadata logged**
- Same scorer config (guidelines text, few-shot examples, JSONPath) -- **not logged**
- Same grading thresholds and scoring formula -- **hardcoded, not logged**
- Same scorer temperature and max_completion_tokens -- **hardcoded, not logged**
- Same trace transformer order for fingerprint matching -- **hardcoded, not logged**

---

## 12. Report Artifacts

`r1_evals` can produce three distinct report types. They differ in trigger mechanism, content, whether an LLM is involved, and scope.

### Overview

| Aspect | Rubric Dashboard | Run Report | Experiment Report |
|---|---|---|---|
| Trigger | `--generate-report` flag during `invoke-and-evaluate` | `r1-evals run report` CLI (post-hoc) | `r1-evals run complete-experiment-report` CLI (post-hoc) |
| Nature | Data visualization (HTML) | LLM-written prose (MD + HTML) | LLM-written prose (MD + HTML) |
| LLM used? | No (deterministic Jinja2 render) | Yes (default: `gpt-5-2025-08-07`) | Yes (two rounds, same default model) |
| Scope | Single run | Single run | All runs in an experiment |
| Input | MLflow feedback / assessments | MLflow traces + assessments + Task definition | Individual Run Reports (from step 1) |
| Requires `--task`? | No | Yes | Yes |
| Artifact name(s) | `rubric_dashboard_{run_id}.html` | `run_report_{timestamp}.md`, `run_report_{timestamp}.html` | Per-run: same as Run Report; experiment-level: markdown file |

### 12.1. Rubric Dashboard

A static HTML dashboard with per-rubric, per-trace scoring details.

**Code path:** `invoke_and_evaluate()` → [`_generate_report()`](../packages/r1_evals/src/r1_evals/workflows/invoke_and_evaluate.py#L222) → [`generate_rubric_dashboard_v2()`](../packages/r1_evals/src/r1_evals/reporting/rubric_dashboard_v2.py)

**How to trigger:** Pass `--generate-report` to the `invoke-and-evaluate` workflow. In `air-assist-agent`, this maps to the `--generate-report` flag on the `eval-flow` CLI command, which passes `generate_report=True` to `invoke_and_evaluate()`.

**Content:** Structured data visualization of criterion-level PASS/FAIL/UNDETERMINED results, error mode detections, ordinal grades, and use-case breakdowns. All data is parsed from MLflow feedback already logged during the evaluation phase. No LLM is involved -- the report is purely deterministic HTML rendered via a Jinja2 template.

**Artifact:** `rubric_dashboard_{run_id}.html` -- logged to the MLflow run via `mlflow.log_artifact()`.

### 12.2. Run Report

An LLM-generated qualitative analysis of a single evaluation run.

**Code path:** `r1-evals run report` CLI → [`generate_run_report()`](../packages/r1_evals/src/r1_evals/reporting/run_report.py#L111) → [`LLMRunAggregator.aggregate()`](../packages/r1_evals/src/r1_evals/aggregators.py#L99)

**How to trigger:** Run the `r1-evals run report` CLI command after an evaluation completes:

```
r1-evals run report --experiment-id <EXP_ID> --run-id <RUN_ID> --task air_assist
```

| Option | Description |
|---|---|
| `--experiment-id` | MLflow experiment ID |
| `--run-id` | MLflow run ID |
| `--task` (required) | Task key from `r1_evals.tasks.task_registry` (e.g. `air_assist`). The Task definition (description, use cases, constraints) is injected as XML context into the LLM prompt. |
| `--model` | Model used to *write* the report (default: `gpt-5-2025-08-07`) |
| `--no-upload` | Print report to stdout instead of uploading to MLflow |
| `--system-prompt-file` | Path to a custom system prompt (must contain `{scorer_context}` and `{task_xml}` placeholders) |

**Content:** The `LLMRunAggregator` reads all trace assessments (feedback, rationales, scores) from MLflow and produces a structured Markdown write-up covering strengths, error modes, recurring themes, and qualitative insights.

**Artifacts:** `run_report_{timestamp}.md` and `run_report_{timestamp}.html` -- logged to the MLflow run via `MlflowClient.log_artifact()` (unless `--no-upload`).

**Note:** This command is a separate post-hoc step. It is **not** part of the `invoke-and-evaluate` workflow and is **not** called by the `air-assist-agent` `eval-flow` command.

### 12.3. Experiment Report

A two-phase pipeline that generates individual Run Reports for every run in an experiment, then synthesizes them into an experiment-level summary.

**Code path:** `r1-evals run complete-experiment-report` CLI → Step 1: `LLMRunAggregator` per run (parallel) → Step 2: [`generate_experiment_report()`](../packages/r1_evals/src/r1_evals/reporting/experiment_report.py)

**How to trigger:**

```
r1-evals run complete-experiment-report --experiment-id <EXP_ID> --task air_assist
```

| Option | Description |
|---|---|
| `--experiment-id` (required) | MLflow experiment ID |
| `--task` (required) | Task key (e.g. `air_assist`) |
| `--model` | Model for report generation (default: `gpt-5-2025-08-07`) |
| `--output` | Output path for the experiment-level markdown file (default: auto-generated) |

**Content -- Step 1 (per-run reports):** Identical to the Run Report above. Each run's traces and assessments are fed to `LLMRunAggregator` to produce individual run-level reports. These are uploaded to MLflow as artifacts on each run.

**Content -- Step 2 (experiment synthesis):** All individual run reports are fed to the LLM with `EXPERIMENT_REPORT_PROMPT`, which produces a five-section cross-run synthesis:

1. **Executive Summary** -- overall performance, strengths, critical issues, strategic recommendations (non-technical)
2. **Question Analysis: What Works Well** -- patterns in well-answered questions with detailed examples
3. **Question Analysis: What Doesn't Work Well** -- patterns in poorly-answered questions with detailed examples
4. **Technical Feedback for Model Developers** -- error patterns, dataset-specific issues, use-case breakdown, concrete improvement suggestions
5. **Information Gaps and Improvement Suggestions** -- areas needing further investigation

**Artifacts:** Per-run `run_report_{timestamp}.md/.html` (same as Run Report), plus an experiment-level markdown file.

### Available Task keys

Tasks are loaded from TOML files in `r1_evals/configs/tasks/`. The `air-assist-agent` project should use `air_assist`. The full set of registered tasks (as of `r1_evals >= 0.7.19`):

- `air_assist`
- `air_for_review_issues`
- `air_for_review_key`
- `air_for_review_relevance`
- `custom_analysis_types`
- `deposition_transcript_summarization`
- `fact_extraction`
- `memo_generator`


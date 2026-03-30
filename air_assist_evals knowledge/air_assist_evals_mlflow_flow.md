# air_assist_evals MLflow Logging Flow

Mermaid diagram of the `uv run air-assist-evals eval-flow` pipeline, showing every MLflow logging point.

## Diagram

```mermaid
flowchart TD
    CLI["CLI: air-assist-evals eval-flow"]
    CLI --> ParseArgs["Parse CLI args<br/>--dataset, --model-version,<br/>--experiment-name, --full-evals,<br/>--generate-report, --max-rubrics"]
    ParseArgs --> SelectEvalSet{"--full-evals?"}
    SelectEvalSet -->|Yes| FullSet["eval_set = air_assist_v2<br/>(18 scorers)"]
    SelectEvalSet -->|No| MinSet["eval_set = air_assist_v2_minimal<br/>(1 scorer: RubricV2)"]
    FullSet --> Orchestration
    MinSet --> Orchestration

    subgraph orchLayer ["orchestration.py: run_air_assist_eval_flow"]
        Orchestration["mlflow.set_tracking_uri<br/>mlflow.login<br/>get_full_experiment_name"]
        Orchestration --> DatasetLoop["FOR EACH dataset"]
        DatasetLoop --> InvokeAndEval["asyncio.run invoke_and_evaluate"]
        InvokeAndEval --> FlushOuter["mlflow.flush_trace_async_logging"]
    end

    subgraph iae ["r1_evals: invoke_and_evaluate"]
        SetupExp["_setup_experiment<br/>mlflow.set_experiment"]
        StartRun["mlflow.start_run"]
        CheckNew{"New run?"}
        LogGit["set_mlflow_git_tags"]
        LogParams["_log_run_params"]
        SetupRunner["runner.setup<br/>mlflow.langchain.autolog"]
        LoadRubrics["Load rubrics from glob_pattern<br/>Filter by dataset"]
        Plan["compute_invocation_plan<br/>(skip existing traces)"]
        InvokeLoop["_invoke_from_plan"]
        PostMetrics["_log_post_invocation_metrics"]
        GenReport{"--generate-report?"}
        ReportGen["_generate_report"]

        SetupExp --> StartRun
        StartRun --> CheckNew
        CheckNew -->|Yes| LogGit
        CheckNew -->|No| SetupRunner
        LogGit --> LogParams
        LogParams --> SetupRunner
        SetupRunner --> LoadRubrics
        LoadRubrics --> Plan
        Plan --> InvokeLoop
        InvokeLoop --> PostMetrics
        PostMetrics --> GenReport
        GenReport -->|Yes| ReportGen
        GenReport -->|No| EndRun["End run"]
        ReportGen --> EndRun
    end

    InvokeAndEval --> SetupExp

    subgraph invokeDetail ["_invoke_from_plan: per rubric"]
        StartSpan["mlflow.start_span<br/>name: invoke_{use_case}_{idx}<br/>inputs: rubric_input<br/>attrs: use_case, dataset_id"]
        RunModel["AirAssistRunner.invoke_model<br/>→ agent.evals_complete"]
        SetOutput["span.set_outputs<br/>(full agent response dict)"]
        AutoLog["LangChain autolog captures<br/>nested LLM/tool spans"]

        StartSpan --> RunModel
        RunModel --> SetOutput
        RunModel -.-> AutoLog
    end

    InvokeLoop --> StartSpan

    subgraph postMetrics ["_log_post_invocation_metrics"]
        FlushTraces["mlflow.flush_trace_async_logging"]
        FetchTraces["mlflow.search_traces"]
        LogExecTime["log_execution_time_percentiles"]
        LogTokens["log_token_usage_metrics"]
        EvalAsync["evaluate_run_async"]
        CalcPass["calculate_pass_rate"]

        FlushTraces --> FetchTraces
        FetchTraces --> LogExecTime
        LogExecTime --> LogTokens
        LogTokens --> EvalAsync
        EvalAsync --> CalcPass
    end

    PostMetrics --> FlushTraces

    subgraph evalAsync ["evaluate_run_async: scoring pass"]
        ResolveScorers["Resolve scorers from eval_set"]
        SetScorerTag["mlflow.set_tag<br/>eval.scorer_model"]
        ScoringLoop["FOR EACH scorer x trace"]
        ScoreCall["scorer.score trace"]
        LogFeedback["mlflow.log_feedback<br/>name, value, rationale,<br/>source, metadata"]
        OrdinalGrade["compute_and_log_ordinal_grades"]
        LogOrdinal["mlflow.log_feedback<br/>name=ordinal_grade<br/>value=Good/Acceptable/Partial/Poor/Critical Error"]
        AggMetrics["compute_aggregate_metrics"]
        LogAgg["mlflow.log_metrics<br/>{scorer}_avg<br/>{scorer}_avg_{use_case}"]

        ResolveScorers --> SetScorerTag
        SetScorerTag --> ScoringLoop
        ScoringLoop --> ScoreCall
        ScoreCall --> LogFeedback
        LogFeedback --> ScoringLoop
        ScoringLoop -->|"all done"| OrdinalGrade
        OrdinalGrade --> LogOrdinal
        LogOrdinal --> AggMetrics
        AggMetrics --> LogAgg
    end

    EvalAsync --> ResolveScorers

    subgraph scorerTypes ["Scorer feedback output types"]
        direction LR
        RubricV2["RubricV2<br/>value: float 0.0-1.0<br/>rationale: criteria table + error modes<br/>metadata: rubric meta + detected_error_modes<br/>source: LLM_JUDGE"]
        CustomG["CustomGuidelines<br/>value: true/false/unknown<br/>rationale: assessment + evidence table<br/>source: LLM_JUDGE"]
        ErrorM["ErrorMode<br/>value: true/false/unknown<br/>(true = error present)<br/>rationale: assessment + evidence table<br/>source: LLM_JUDGE"]
        CitVal["CitationValidation<br/>summary value: float<br/>rationale: counts<br/>source: CODE"]
    end

    ScoreCall -.-> scorerTypes

    subgraph mlflowLog ["All MLflow logging points summary"]
        direction LR

        subgraph params ["log_param / log_params"]
            P1["runner_class, runner_name"]
            P2["config_version, model, temperature, ..."]
            P3["eval_set, rubrics_count"]
            P4["n_repetitions, max_rubrics, n_variants"]
            P5["model_version, workspace_id, subset_id"]
            P6["dataset"]
        end

        subgraph tags ["set_tag"]
            T1["mlflow.source.type = PROJECT"]
            T2["mlflow.source.git.commit"]
            T3["mlflow.source.git.branch"]
            T4["mlflow.source.git.repoURL"]
            T5["mlflow.source.name"]
            T6["eval.scorer_model"]
        end

        subgraph metrics ["log_metrics / log_batch"]
            M1["execution_time_s per trace"]
            M2["execution_time_p50/p90/p95_s"]
            M3["prompt/completion/total/reasoning/cached_tokens per trace"]
            M4["avg_* token aggregates"]
            M5["total_llm_calls, llm_calls_per_trace"]
            M6["{scorer}_avg"]
            M7["{scorer}_avg_{use_case}"]
            M8["total_pass_rate, max_k"]
            M9["pass@k, pass^k"]
        end

        subgraph feedback ["log_feedback"]
            F1["RubricV2 per trace"]
            F2["custom_guidelines per trace per scorer"]
            F3["errors_* per trace per scorer"]
            F4["citation_validation_summary per trace"]
            F5["ordinal_grade per trace"]
        end

        subgraph tables ["log_table"]
            TB1["rubrics.json<br/>name, dataset, use_case,<br/>inputs, variants, author, path"]
        end

        subgraph artifacts ["log_artifact"]
            A1["rubric_dashboard_{id}.html<br/>(if --generate-report)"]
        end
    end

    subgraph notLogged ["NOT logged to MLflow"]
        direction LR
        NL1["r1_evals wheel version / git commit"]
        NL2["Rubric contents: expectations, error modes"]
        NL3["Scorer config: guidelines text, prompts"]
        NL4["Dataset as mlflow.log_input"]
        NL5["priority_use_cases list"]
        NL6["Rate limiter config"]
    end
```

## Flow Description

1. **CLI Parsing**: `eval_flow()` in `commands/run_eval_flow.py` parses CLI args and selects the eval set (`air_assist_v2` for `--full-evals`, `air_assist_v2_minimal` otherwise).

2. **Orchestration Loop**: `run_air_assist_eval_flow()` in `orchestration.py` sets up MLflow tracking, resolves the experiment name, and iterates over each requested dataset. Each dataset gets its own `invoke_and_evaluate()` call, creating a separate MLflow run.

3. **Experiment Setup**: `_setup_experiment()` configures MLflow and sets the experiment.

4. **Run Initialization**: `mlflow.start_run()` creates or resumes a run. On new runs, `set_mlflow_git_tags()` logs git provenance from the `air-assist-agent` repo, and `_log_run_params()` logs all runner params (model config, workspace/subset IDs, eval set, rubric count, etc.).

5. **Runner Setup**: `AirAssistRunner.setup()` → `LangChainRunner.setup()` enables `mlflow.langchain.autolog(silent=True)`.

6. **Rubric Loading**: Rubrics are loaded from the glob pattern specified in the eval set TOML (e.g. `air_assist/**/*.rubric.toml`), optionally filtered by dataset. Rubric metadata is logged to the `rubrics.json` table.

7. **Invocation Plan**: `compute_invocation_plan()` determines which rubric inputs still need invocations (for incremental runs).

8. **Model Invocation**: For each rubric, `mlflow.start_span` creates a trace with the rubric input as span input. `AirAssistRunner.invoke_model()` calls the Air Assist agent. LangChain autolog captures nested spans for all LLM calls and tool uses within each invocation.

9. **Post-Invocation Metrics**: After all invocations:
   - Traces are flushed and fetched.
   - `log_execution_time_percentiles()` logs per-trace and aggregate (p50/p90/p95) execution times.
   - `log_token_usage_metrics()` logs per-trace and aggregate token usage.

10. **Scoring Pass**: `evaluate_run_async()` runs all configured scorers against all traces:
    - Each scorer produces feedback logged via `mlflow.log_feedback`.
    - RubricV2: float score + criteria rationale + metadata with detected error modes.
    - CustomGuidelines: true/false/unknown + evidence table.
    - ErrorMode: true/false/unknown (inverted polarity) + evidence.
    - CitationValidation: float summary score + counts.

11. **Ordinal Grading**: After scoring, `compute_and_log_ordinal_grades()` combines RubricV2 criteria pass rates and error detection to assign each trace a grade (Good/Acceptable/Partial/Poor/Critical Error), logged as `ordinal_grade` feedback.

12. **Aggregate Metrics**: `compute_aggregate_metrics()` produces per-scorer averages and per-scorer-per-use-case averages, logged as `mlflow.log_metrics`.

13. **Pass Rate**: `calculate_pass_rate()` computes `total_pass_rate`, `pass@k`, and `pass^k` from ordinal grades.

14. **Report Generation** (optional): If `--generate-report` is set, `generate_rubric_dashboard_v2()` creates an HTML dashboard artifact. The dashboard computes additional derived values (grade distributions, synthetic question IDs, per-question pass rates, merged error mode strings) that are NOT logged back to MLflow.

15. **Cleanup**: `os._exit(0)` terminates the process to prevent MLflow/LangChain atexit handler hangs.

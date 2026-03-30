# r1_evals Evaluation Pipeline -- MLflow Logging Flow

Companion diagram for [r1_evals_mlflow_audit.md](r1_evals_mlflow_audit.md).

**Reading the diagram:**

- **Cylinder shapes** = data that is **logged to MLflow** (tagged with LOGGED and the MLflow feature type: TAG, PARAM, METRIC, FEEDBACK, TABLE, SPAN, ARTIFACT)
- **Amber-background rectangles** = settings that are **consumed but NOT logged** to MLflow. Each is a **standalone annotation** pointing only to the single pipeline step where that setting is consumed -- it does not propagate to subsequent steps.
- **Plain rectangles** = pipeline execution steps (function calls, decisions)
- **Solid arrows** = pipeline flow
- **Dotted arrows** = connect a NOT LOGGED setting to the step it affects

```mermaid
flowchart TD
    classDef notLogged fill:#f9e2af,stroke:#e6a817,color:#5c4800

    Start(["invoke-and-evaluate"]) --> setupExp["mlflow.set_experiment()"]
    setupExp --> startRun["mlflow.start_run()"]

    startRun --> isNew{New run?}
    isNew -->|Resume| invPlan
    isNew -->|Yes| gitTags

    NL_wheel["NOT LOGGED\nr1_evals wheel identity\nstatic 0.1.0, no commit SHA"]:::notLogged -.->|"consumed at import"| startRun

    subgraph gitProv [Tags: Git Provenance -- agent repo only]
        gitTags["set_mlflow_git_tags()"]
        gitTags --> tagCommit[("LOGGED: TAG\nmlflow.source.git.commit")]
        gitTags --> tagBranch[("LOGGED: TAG\nmlflow.source.git.branch")]
        gitTags --> tagRepo[("LOGGED: TAG\nmlflow.source.git.repoURL")]
    end

    gitProv --> runParams

    subgraph runParamsBlock [Params: Run Configuration]
        runParams["_log_run_params()"]
        runParams --> pRunner[("LOGGED: PARAM\nrunner_class\nrunner_name")]
        runParams --> pVersion[("LOGGED: PARAM\nconfig_version")]
        runParams --> pRunnerP[("LOGGED: PARAM\nrunner.get_params()\nmodel_name, temperature, ...")]
        runParams --> pEvalSet[("LOGGED: PARAM\neval_set\nrubrics_count")]
        runParams --> pRepeat[("LOGGED: PARAM\nn_repetitions\nn_variants")]
    end

    NL_configToml["NOT LOGGED\nEval set config TOML:\nguidelines, few-shot examples,\nJSONPath, error descriptions"]:::notLogged -.->|"defines scorers"| runParams

    runParamsBlock --> rubricLoad

    subgraph rubricBlock [Table: Rubric Metadata]
        rubricLoad["log_rubrics()"]
        rubricLoad --> tblRubrics[("LOGGED: TABLE\nrubrics.json\nname, dataset, use_case,\ninputs, author, full_path")]
    end

    NL_rubricContents["NOT LOGGED\nRubric contents:\nexpectations, error_modes,\nmaterial flags, descriptions"]:::notLogged -.->|"loaded from wheel"| rubricLoad
    NL_rubricSchema["NOT LOGGED\nRubric schema version\nv1 vs v2"]:::notLogged -.->|"determines scoring logic"| rubricLoad
    NL_rubricOverride["NOT LOGGED\nrubric_pattern_override\nCLI arg"]:::notLogged -.->|"may replace rubric set"| rubricLoad

    rubricBlock --> invPlan["compute_invocation_plan()"]

    NL_transformers["NOT LOGGED\nTrace transformers\nand priority order:\nNoOp, OpenAI, LangChain"]:::notLogged -.->|"fingerprint matching"| invPlan

    invPlan --> traceLoop

    subgraph traceBlock [Traces: Per Rubric Input]
        traceLoop["mlflow.start_span()"]
        traceLoop --> spanIn[("LOGGED: SPAN\ninputs: question/messages")]
        traceLoop --> spanOut[("LOGGED: SPAN\noutputs: model response")]
        traceLoop --> spanAttr[("LOGGED: SPAN\nattr: use_case, dataset_id")]
        traceLoop --> spanDur[("LOGGED: SPAN\nduration: auto-captured")]
    end

    traceBlock --> flushTraces["mlflow.flush_trace_async_logging()"]
    flushTraces --> execMetrics

    subgraph execBlock [Metrics: Execution Time]
        execMetrics["log_execution_time_percentiles()"]
        execMetrics --> mExecPer[("LOGGED: METRIC\nexecution_time_s\nper trace, step-indexed")]
        execMetrics --> mExecPct[("LOGGED: METRIC\nexecution_time_p50_s\nexecution_time_p90_s\nexecution_time_p95_s")]
    end

    execBlock --> tokenBlock

    subgraph tokenMetrics [Metrics: Token Usage]
        tokenBlock["log_token_usage_metrics()"]
        tokenBlock --> mTokPer[("LOGGED: METRIC\nprompt_tokens\ncompletion_tokens\ntotal_tokens\nreasoning_tokens\ncached_tokens\nllm_calls_per_trace")]
        tokenBlock --> mTokAgg[("LOGGED: METRIC\navg_prompt_tokens\navg_completion_tokens\navg_total_tokens\navg_reasoning_tokens\navg_cached_tokens\navg_llm_calls_per_trace\ntotal_llm_calls")]
    end

    tokenMetrics --> evalAsync["evaluate_run_async()"]
    evalAsync --> scoringLoop

    subgraph scoringBlock [Feedback: Per Scorer x Trace]
        scoringLoop["scorer.score()"]
        scoringLoop --> logFb["mlflow.log_feedback()"]
        logFb --> fbName[("LOGGED: FEEDBACK\nname, value")]
        logFb --> fbRat[("LOGGED: FEEDBACK\nrationale")]
        logFb --> fbMeta[("LOGGED: FEEDBACK\nmetadata\nincl. judge model, error_modes")]
        logFb --> fbSrc[("LOGGED: FEEDBACK\nsource type + id")]
    end

    NL_judgePrompts["NOT LOGGED\nLLM judge system prompts:\n- rubric grading\n- error mode detection\n- custom guidelines\n- few-shot formatting"]:::notLogged -.->|"shape LLM judge behavior"| scoringLoop
    NL_strategy["NOT LOGGED\nGrading strategy:\ngrade_simultaneously vs\ngrade_individually"]:::notLogged -.->|"single vs multi-call"| scoringLoop
    NL_schemas["NOT LOGGED\nStructured output schemas:\nCriterionGradeV2\nRubricGradingResultV2\nErrorModeDetectionBatch\nassessment_response"]:::notLogged -.->|"constrain LLM output"| scoringLoop
    NL_scorerModel["NOT LOGGED\nDefault scorer model:\ngpt-4.1-mini-2025-04-14\ntemperature: 0.0\nmax_completion_tokens: 10000"]:::notLogged -.->|"when no --model override"| scoringLoop

    scoringBlock --> ordinalBlock

    subgraph ordinalGrades [Feedback: Ordinal Grades]
        ordGrade["compute_and_log_ordinal_grades()"]
        ordGrade --> fbOrd[("LOGGED: FEEDBACK\nordinal_grade:\nGood / Acceptable / Partial /\nPoor / Critical Error")]
    end

    NL_thresholds["NOT LOGGED\nOrdinal thresholds:\nGood >= 75%\nAcceptable >= 50%"]:::notLogged -.->|"determine grade bands"| ordGrade
    NL_formula["NOT LOGGED\nScore formula:\nmaterial wt=2, non-material wt=1\nPASS=1.0, FAIL=0.0\nUNDETERMINED=0.5"]:::notLogged -.->|"criteria to score"| ordGrade

    ordinalGrades --> aggBlock

    subgraph aggMetrics [Metrics: Aggregates]
        agg["compute_aggregate_metrics()"]
        agg --> mAvg[("LOGGED: METRIC\nscorer_name_avg")]
        agg --> mAvgUC[("LOGGED: METRIC\nscorer_name_avg_use_case")]
    end

    aggBlock --> scorerModelTag

    subgraph scorerModelBlock [Tag: Scorer Model]
        scorerModelTag["MlflowClient.set_tag()"]
        scorerModelTag --> tagScorerModel[("LOGGED: TAG\neval.scorer_model")]
    end

    scorerModelBlock --> passRateBlock

    subgraph passMetrics [Metrics: Pass Rate]
        passCalc["calculate_pass_rate()"]
        passCalc --> mPassAt[("LOGGED: METRIC\npass@k")]
        passCalc --> mPassPow[("LOGGED: METRIC\npass^k")]
        passCalc --> mMaxK[("LOGGED: METRIC\nmax_k")]
    end

    NL_passDef["NOT LOGGED\nPassing grades:\nGood, Acceptable"]:::notLogged -.->|"defines 'pass'"| passCalc

    passMetrics --> genReport{Generate report?}
    genReport -->|Yes| reportBlock
    genReport -->|No| runDone

    subgraph reportArtifact [Artifact: Dashboard]
        reportUpload["mlflow.log_artifact()"]
        reportUpload --> artDash[("LOGGED: ARTIFACT\nrubric_dashboard.html")]
    end

    reportBlock --> runDone(["Run complete"])

    runDone --> cliLogTags(["Separate CLI: log_tags"])
    runDone --> cliThreshold(["Separate CLI: check_threshold"])

    subgraph evalTagsBlock [Params + Tags: Eval Context]
        cliLogTags --> pAgent[("LOGGED: PARAM\neval.agent\neval.eval_set\neval.dataset")]
        cliLogTags --> pModel[("LOGGED: PARAM\neval.model_name\neval.config_version")]
        cliLogTags --> pCounts[("LOGGED: PARAM\neval.rubrics_count\neval.sample_size")]
        cliLogTags --> tGit[("LOGGED: TAG\neval.git_sha\neval.branch\neval.dirty")]
        cliLogTags --> tMeta[("LOGGED: TAG\neval.repo, eval.team\neval.source\neval.run_type\neval.environment\neval.triggered_by_user")]
    end

    subgraph threshBlock [Metrics: Threshold Check]
        cliThreshold --> mPass[("LOGGED: METRIC\neval.pass")]
        cliThreshold --> mGoodPct[("LOGGED: METRIC\neval.good_pct")]
    end
```

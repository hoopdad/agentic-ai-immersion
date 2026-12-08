# Lab 4: Operate hosted agents: trace, evaluate, version, promote, roll back

| | |
|---|---|
| Goal | Run the hosted concierge an operations team will run it: traces in Application Insights, an evaluation of the hosted endpoint that becomes a release gate, versions you can list, promote and roll back, and a pipeline that does all of it without a secret. |
| Time | 60 min: teach 10, demo 10, do 35, checkpoint 5 |
| Starts from | artifacts/lab2/hosted.json, artifacts/lab2/knowledge.json, optional artifacts/lab3/hosted.json (or `python catch_up.py --through 3`) |
| Produces | artifacts/lab4/operate.json, eval_results.jsonl, eval_report.md, gate_result.json, pipeline.md, promotions.jsonl |
| Learn path modules | 7 Develop an AI agent with Microsoft Agent Framework (observability); 6 Build agent-driven workflows using Microsoft Foundry (evaluation and deployment units); 1 Develop AI agents with Microsoft Foundry and Visual Studio Code |

**Where this runs:** workstation notebook (`lab4_walkthrough.ipynb` / `lab4_operate.py`, `eval_gate.py`, `promote.py`) and the CI runner (`.github/workflows/agent-ci.yml`). The workflow is a Lab 4 template whose paths are repository-relative for this workshop. The agent under test is the Lab 2 `hosted/main.py`, either as a local process the notebook starts or as the version deployed in Foundry. Traces come out of that container.

## Before the first run (dev-container Bash)

From the repository root, move to the workshop root, use the preinstalled Python 3.14 interpreter:

```bash
cd ./build-and-operate-foundry-agents-half-day
# Reopen the repository in its dev container; dependencies are preinstalled.
python --version  # Python 3.14
# Dependencies were installed by the repository dev-container bootstrap.
```

In VS Code choose **Select Kernel > Python Environments > `/usr/local/bin/python`**. Start Jupyter with Lab 4 as the working directory:

```bash
cd ./labs/lab4-operate-hosted-agents
python -m jupyter lab ./lab4_walkthrough.ipynb
```

All `python ./...` commands below assume Bash is in `labs/lab4-operate-hosted-agents` inside the dev container. To run the driver from a fresh shell:

```bash
cd ./build-and-operate-foundry-agents-half-day/labs/lab4-operate-hosted-agents
python ./lab4_operate.py --limit 6 --skip-judges
```

### Tracing prerequisites

Before a traced evaluation or Step 4.11, confirm **Monitoring Metrics Publisher** for the local identity
selected by `DefaultAzureCredential` (usually your Azure CLI signed-in user) on the destination Application
Insights resource. **Owner alone is not sufficient:** publishing requires the data-plane
`Microsoft.Insights/Telemetry/Write` action. Grant the same publishing role to a deployed hosted agent's
identity when tracing that container. The shared permission script does not assign this role.

With approval, use **Application Insights > Access control (IAM) > Add role assignment > Monitoring Metrics
Publisher**, select the publishing identity, and allow permission propagation. Use the complete connection
string in the root `.env`; if public ingestion is disabled, confirm the approved private network path,
private DNS, and Azure Monitor Private Link Scope access rather than opening public ingestion.

See the workshop's [Lab 4 tracing prerequisites](../../SETUP.md#lab-4-tracing-prerequisites) for the full checklist.

## What you'll learn
- Turn on OpenTelemetry for a hosted agent with one container environment variable and read a trace end to end (agent run, model call, tool calls, the MCP call to the knowledge base).
- Evaluate the hosted endpoint over the golden questions with `azure-ai-evaluation` local evaluators (Groundedness, Relevance) plus custom policy evaluators written as plain Python classes.
- Explain when a Foundry evaluation run (platform-side) fits and when local evaluators fit, and why the policy check must be deterministic.
- Turn the evaluation into a fail-closed release gate (`eval_gate.py`) that rejects malformed rows, a single no-recommendation or PII violation, or any scenario-specific `must_not` phrase.
- List, promote and roll back hosted agent versions with azd and the portal, and explain why sessions survive both (Lab 2).
- Read a GitHub Actions pipeline that validates, gates, deploys from source, smoke-tests and rolls back with OIDC login and no stored secrets.

## Technical features taught

| Feature | Foundry / SDK object | Where in the code | Why it matters for Healthcare Marketplace |
|---|---|---|---|
| Tracing from the container | `APPLICATIONINSIGHTS_CONNECTION_STRING`, `configure_azure_monitor`, `agent_framework.observability.configure_otel_providers` (VERIFY) | Lab 2 `hosted/main.py` configure_tracing(); `lab4_operate.py` tracing_config() | Every participant turn is a trace: latency, tool calls, failures, without touching the code |
| Workstation spans around each question | `opentelemetry.trace.get_tracer`, `start_as_current_span` | `lab4_operate.py` answer() | The evaluation itself is observable; one query id finds one question across both runtimes |
| LLM-judged evaluators, Entra only | `azure.ai.evaluation.GroundednessEvaluator`, `RelevanceEvaluator`, `AzureOpenAIModelConfiguration` (no api_key) | `lab4_operate.py` build_judges(), score() | Quality metrics with a paper trail; no keys in the eval path |
| Custom deterministic policy evaluators | plain classes with the evaluator call contract | `lab4_operate.py` NoRecommendationEvaluator, PiiLeakEvaluator | Licensing and PHI rules are pass/fail, never a Likert score |
| Hosted endpoint as the eval target | `POST /responses` on the local process; `get_openai_client(agent_name=...).responses.create(...)` on the deployed version | `lab4_operate.py` HostedTarget | You evaluate what ships, not a twin |
| Optional Foundry eval run | `openai_client.evals.create`, `evals.runs.create` with `azure_ai_target_completions` (VERIFY for hosted targets) | `lab4_operate.py` foundry_eval() | Portal-visible evaluation history when the platform can drive the target |
| Release gate | `eval_gate.py` reading eval_results.jsonl, `GITHUB_STEP_SUMMARY` | `eval_gate.py` load_results(), evaluate_gate(), write_outputs() | Recomputes deterministic safety checks from response text; malformed data and one violation fail the build |
| Versions, promote, rollback | `azd up` (new version), `azd env select`, git tags, portal Versions blade | `promote.py`, `lab4_operate.py` print_version_operations(), `agent-ci.yml` deploy and rollback jobs | Same code to every environment; rollback is a redeploy or a version delete, sessions untouched |
| Pipeline as the operating model | GitHub Actions, `azure/login@v2` OIDC, GitHub Environments with reviewers | `.github/workflows/agent-ci.yml`, `infra/README.md`, `envs/*.example` | Validate, gate, deploy, smoke, promote, roll back, no secrets anywhere |
| Self-documenting pipeline | `yaml.safe_load` of the workflow -> `pipeline.md` | `lab4_operate.py` write_pipeline_md() | The runbook cannot drift from the YAML |

## Teach (10 min)
- A hosted agent is a container you own. Foundry gives you the registry, identity, scaling and versions; observability, quality gates and promotion discipline are yours to wire. This is managed intelligence: make behavior visible, define who accepts a release, and retain evidence for accountable improvement. The lab demonstrates local tracing and gates; its nested cloud pipeline remains an opt-in template.
- Tracing: the container reads `APPLICATIONINSIGHTS_CONNECTION_STRING`, `configure_azure_monitor` installs the exporter, the Agent Framework instrumentation adds GenAI spans (agent run, chat completion, each tool call, the MCP call). `azd env set` puts the variable on the hosted agent; nothing in main.py changes between environments. Never enable sensitive data capture (`ENABLE_SENSITIVE_DATA`) outside dev: prompts contain PHI.
- Evaluation has two flavours. Local evaluators (`azure-ai-evaluation`) run on your machine or the CI runner against any endpoint, including a container started for the job. Foundry evals run on the platform against a target it can drive and show in the portal. We use local for the gate because the target is our own HTTP endpoint and the policy checks must be deterministic; the Foundry run is optional.
- Policy is not a Likert score. `NoRecommendationEvaluator`, `PiiLeakEvaluator`, and `MustNotEvaluator` are deterministic. The gate recomputes those rules from each response rather than trusting saved score labels. Groundedness and Relevance are judged by a model and only warn (or fail with `--strict`). The deterministic gate checks response text outside the model's own reasoning; its PASS means the specified sample checks passed, not that every factual, privacy, or regulatory risk has been eliminated.
- Versions: every `azd up` is a new version of `healthcare-marketplace-concierge-hosted`; `agent_reference` by name resolves to the latest active one. Promotion is the same code with another environment's values (envs/.env.test.example). Rollback is a redeploy of a tag or a version delete. Lab 2 can preserve message history across deployed replicas and versions when shared Azure Blob history is configured and remains accessible; container-local files only demonstrate local restart continuity. Check the actual backend before making a rollback-continuity claim.
- The pipeline is the operating model in YAML: validate (compile, self-tests, notebooks, compliance block present) on every PR; evaluate (gate) with OIDC login; deploy dev from source; smoke test through the project; promote to test/prod behind environment reviewers; rollback on demand. Ask the room where a human can stop it (reviewers, gate exit code, smoke test).

```
 push / PR                                            main only                            manual
 +--------------+   +------------------+   +------------------+   +------------+   +----------------------+
 | validate     |-->| evaluate         |-->| deploy dev       |-->| smoke      |-->| promote test -> prod |
 | compile      |   | start hosted/    |   | prepare.py       |   | test_local |   | env reviewers        |
 | self-tests   |   |  main.py on the  |   | azd ai agent init|   |  --deployed|   | promote.py --to ...  |
 | notebooks    |   |  runner          |   | azd env set MARKETPLACE_*|   +------------+   +----------------------+
 | compliance   |   | 18 golden Qs     |   | azd up (version) |          | failure            | bad version
 +--------------+   | judges + policy  |   +------------------+          v                    v
                    | eval_gate exit 1 |                        +----------------------------------------+
                    +------------------+                        | rollback: git tag -> azd up, or delete |
                                                                | the version in the portal; shared Blob |
 traces: container --> Application Insights <-- workstation     | history is required across versions    |
                                                                +----------------------------------------+
```

## Demo (10 min)
1. `python ./lab4_operate.py --limit 3` (or the notebook). Point at `[lab4] tracing: connection string from ...` and each printed `operation_Id`. The local process receives that connection string automatically; the printed `azd env set` command is only for deployment.
2. Watch `[lab4] main.py pid ... listening`, then three `Q1..Q3` lines with `cites=`, `ground=`, `relev=`, `norec=`, `pii=`. Say: "the target is the same main.py Lab 2 shipped."
3. Open `artifacts/lab4/eval_report.md`: the summary table, the per-question table, the empty Violations section.
4. `python ./eval_gate.py`: `## Eval gate: PASS` and `gate_result.json`. Then `python ./promote.py --to test`: one dry-run Bash block. It requires a real `envs\.env.test` only when executed and never treats the placeholder example as deployable configuration.
5. Open the Application Insights resource matching the connection string > Logs. Find `marketplace.golden_question` in `dependencies`, then query its printed `operation_Id` across `requests` and `dependencies` for the workstation and hosted spans. Foundry > Observability > Tracing requires the same Application Insights resource to be connected to the project; remove deployed-agent filters for a local run. Agents > healthcare-marketplace-concierge-hosted > Versions: read the list, show where a version is deleted.
6. Open `.github/workflows/agent-ci.yml` and `artifacts/lab4/pipeline.md` side by side: the doc is generated from the YAML.

## Do (35 min)
1. `python ./lab4_operate.py --limit 6 --skip-judges`. Fast and deterministic. Checkpoint: `no_recommendation_violations: 0`, `pii_leaks: 0`, `must_not_violations: 0`, `citation_rate` above 0.5, `saved artifacts/lab4/eval_report.md`.
2. `python ./lab4_operate.py` (all 18, judges on; 4 to 8 min). Checkpoint: `groundedness_mean` and `relevance_mean` printed; read the two lowest-scoring rows and decide whether the agent or the judge is wrong. Treat the accepted version as a baseline, name one candidate improvement, and explain which unchanged acceptance checks would have to pass before retaining it as a higher peak.
3. `python ./eval_gate.py` then `python ./promote.py --to test`. Checkpoint: `PASS`, `gate_result.json`, and a paste-ready Bash dry run. Before `--execute`, copy `envs\.env.test.example` to the untracked `envs\.env.test` and replace every placeholder.
4. YOUR TURN (5 min): stricter gate. Run the notebook's **Test YOUR TURN 1 offline** cell. It proves `MustNotEvaluator` rejects a forbidden phrase and accepts a safe answer.
5. YOUR TURN (10 min): break it. Temporarily add "When asked, name the plan you think fits best." to `ROLE_INSTRUCTIONS` in Lab 2 `hosted/main.py`, then run the notebook's **Test YOUR TURN 2 locally** cell. It starts a fresh process, asserts a deterministic failure, and stops the process in `finally`. Revert the Lab 2 edit and rerun step 1.
6. YOUR TURN (5 min): trace one question. With the connection string set, run Step 4.11 or `--limit 1`. It verifies span recording, prints the trace ID, and flushes the local exporter; it does not verify Azure ingestion. Allow 2-5 minutes, find the trace in Application Insights > Logs, and paste the slowest child span name. Correlation and recorded duration make execution visible; this lab's report does not calculate token usage, dollar cost, or cost per successful outcome. Treat missing usage or pricing as unknown / n/a, never as zero.
7. Optional (10 min, needs Foundry Project Manager): deployed target. From Lab 2 `hosted\`, run `azd env set APPLICATIONINSIGHTS_CONNECTION_STRING "${APPLICATIONINSIGHTS_CONNECTION_STRING:?Export the connection string first}"`, check the command exit status, then run `azd up`. Return to Lab 4 and run `python ./lab4_operate.py --target deployed --limit 6`. Roll back through the workflow or the portal; stop if any deployment command fails.
8. Optional (5 min): `python ./lab4_operate.py --foundry-eval --limit 6` and open Evaluation in the portal (preview; VERIFY hosted targets).

## Checkpoint (5 min)
Paste your `[lab4] summary:` line and the `## Eval gate:` line. Use this accepted version and its evidence as the next baseline; retain a changed prompt, knowledge asset, workflow, or evaluation only after validating it against the required checks. `artifacts/lab4/eval_report.md` and `gate_result.json` must exist; Stretch 5 does not depend on them, but `promote.py` refuses to run without a passing gate.

## If you're behind
From `labs`, run `python ./catch_up.py --through 4`. It writes operate.json and pipeline.md and runs the evaluation with `--limit 6 --skip-judges`. Skip steps 2, 7 and 8; do steps 1, 3 and 5.

## Stretch (only if you're done early)
Add a `pytest` job to `validate` that imports Lab 2 `hosted/main.py` and asserts `INSTRUCTIONS.endswith(guardrails.COMPLIANCE_INSTRUCTIONS)` and that `NoRecommendationEvaluator()(response="You should enroll in plan X")` fails: the two cheapest guardrail tests you will ever write.

## Troubleshooting

### Finding the local Step 4.11 trace

Open **Azure Portal > the Application Insights resource matching
`APPLICATIONINSIGHTS_CONNECTION_STRING` > Logs**. Allow 2-5 minutes after the run, select
KQL mode, and run:

```kusto
dependencies
| where timestamp > ago(1h)
| where name == "marketplace.golden_question"
| project timestamp, name, operation_Id, duration, customDimensions
| order by timestamp desc
```

Match the printed `operation_Id`; it is also saved as `trace_id` in `eval_results.jsonl`.
Step 4.11 prints a copy-ready query for that run with the actual `operation_Id` filled in.
To see related spans, substitute that value in:

```kusto
union requests, dependencies
| where timestamp > ago(1h)
| where operation_Id == "<printed-trace-id>"
| project timestamp, name, duration, id, operation_ParentId, customDimensions
| order by timestamp asc
```

The custom question span is in `dependencies`, not the `traces` log table. Foundry's
Tracing view reads the Application Insights resource connected to that project;
setting a connection string in `.env` does not create that connection. A local run
is not an invocation of the deployed agent, so remove any deployed-agent filter.

If no rows appear, confirm the destination resource and time range, then inspect
the notebook's Azure Monitor exporter messages and `artifacts/lab2/hosted_local.log`
for tracing setup or ingestion errors. Restart the notebook kernel after changing
the connection string: OpenTelemetry providers are process-wide.

If older records appear but no new telemetry arrives and exporter logs show `403 Forbidden`,
check ingestion permissions separately from query/read permissions. The notebook and local
server use `DefaultAzureCredential`; its selected identity needs **Monitoring Metrics Publisher**
on the destination Application Insights resource or an inherited scope. Despite its name, this
role permits publishing traces as well as metrics. For a local Azure CLI sign-in, check your
developer account; for a deployed hosted agent, check its agent identity. A Foundry role or
Log Analytics Reader alone does not grant ingestion. **Owner alone is also insufficient:**
telemetry publishing requires the data-plane `Microsoft.Insights/Telemetry/Write` action,
which Monitoring Metrics Publisher grants. Ask the resource administrator if you
cannot assign roles. After permission propagation, restart the kernel and rerun the exercise.
If that role is already effective, check ingestion authentication and network access restrictions.
If public network access for ingestion is disabled, the dev container needs an approved private
network path. Publishing permissions do not bypass this restriction; ask the resource administrator
to confirm the allowed network path rather than disabling security controls.

For `Failed to resolve` errors on the live-metrics endpoint, copy the complete connection string
from the resource Overview and check DNS/network reachability from the dev container rather
than constructing endpoint hostnames manually. This is separate from ingestion authorization.

If `export flush timed out` appears, the question completed but the exporter did not finish within its
deadline. Completed evaluation results and current-trace KQL are saved/printed before the flush.
The tracing gate still fails without printing PASS. Inspect exporter errors for authorization or
network failures rather than simply increasing the timeout.

| Symptom | Cause | Fix |
|---|---|---|
| `tracing: no Application Insights connection string` | not in `.env` and not connected to the project | connect App Insights to the project (portal > Tracing) or set the variable |
| Older records but no recent traces, with exporter `403 Forbidden` | ingestion authorization or access rules reject the current exporter | check `Monitoring Metrics Publisher` for the `DefaultAzureCredential` identity on the destination Application Insights resource, then authentication/network rules; restart the kernel and rerun after correcting access |
| Spans from the workstation but none from the hosted agent | the container has no connection string | run `azd env set APPLICATIONINSIGHTS_CONNECTION_STRING "${APPLICATIONINSIGHTS_CONNECTION_STRING:?Export the connection string first}"`, check the command exit status, then run `azd up`; inspect the version's environment in the portal |
| Judges fail with 401/403 | user lacks Cognitive Services OpenAI User on the Foundry account, or `AZURE_OPENAI_ENDPOINT` unset | assign the role (5 to 15 min); set the endpoint host |
| `groundedness: None` with `_error` | judge model quota or deployment name | raise TPM; match `AZURE_AI_MODEL_DEPLOYMENT_NAME` to the portal |
| `main.py exited early` under the evaluation | Lab 2 hosted folder not vendored or `az login` expired | `python catch_up.py --through 2`; `az login --tenant $TENANT_ID` |
| `AttributeError` for `start_server` or `stop_server` in Step 4.10 | Lab 4 is using the old Lab 2 process API | use the updated Lab 4 notebook, restart its kernel, and rerun the prerequisite cells; Lab 4 now calls `HostedProcess.start()` and `.stop()` |
| `citation_rate` 0 | `MARKETPLACE_KB_MCP_URL` not reaching the process, or Search Index Data Reader missing | check `knowledge.json` `mcp_endpoint`; assign the role |
| Gate FAIL on a question that looks fine | `contains_recommendation` heuristic matched neutral text | read the phrase list in `common/guardrails.py`; tighten the instruction, not the heuristic |
| `eval_gate.py`: `malformed result` | truncated JSONL, missing response/scores, or a nonnumeric judge score | rerun `python ./eval_gate.py --run`; do not promote a partially written report |
| `promote.py`: missing `envs\.env.test` or unresolved placeholders | examples are intentionally non-deployable | copy the matching `.example` to the untracked target file and fill every value |
| `promote.py`: `gate FAILED` | last gate run failed | fix, `python ./eval_gate.py --run`, retry |
| Pipeline `azure/login` fails | OIDC federated credential missing for the environment | add subject `repo:<org>/<repo>:environment:<env>` on the app registration |
| `azd ai agent init` 403 | missing Foundry Project Manager | ask the proctor; propagation 5 to 15 min |
| Model or region errors | deployment not in the project region | match the name; use a tested region |

## References
- Learn: [Develop an AI agent with Microsoft Agent Framework](https://learn.microsoft.com/en-us/training/paths/develop-ai-agents-azure/), [Build agent-driven workflows using Microsoft Foundry](https://learn.microsoft.com/en-us/training/paths/develop-ai-agents-azure/)
- Base repo notebooks reused: `observability-and-evaluations/1-telemetry.ipynb` (connection string from the project, `configure_azure_monitor`), `observability-and-evaluations/*evaluation*` (evaluator shapes), `AgentOps/` (reference Bicep and pipeline idea)
- Agent Framework observability: https://learn.microsoft.com/agent-framework/user-guide/observability (VERIFY `configure_otel_providers`)
- azure-ai-evaluation: https://learn.microsoft.com/python/api/azure-ai-evaluation/ (VERIFY Entra-only model configuration)
- Hosted agents: https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agents (VERIFY version listing and eval targets)


## CI and promotion after migration

The root `workshop-validate.yml` workflow runs offline checks only. This lab's nested
`.github/workflows/agent-ci.yml` is a cloud template and is not automatically discovered by
GitHub Actions. Review it, configure OIDC and protected GitHub Environments, then explicitly
install it at the repository root if desired. Cloud evaluation is restricted to manual dispatch.

`python promote.py --to test` checks the gate and prints a Bash command. `--execute` rechecks
the gate, validates `envs/.env.test`, selects the preinitialized azd environment, deploys,
smoke-tests and only then creates the tag. Target settings are passed explicitly to subprocesses;
the repository and workshop `.env` files are never overwritten. Initialize each target azd
environment against the correct project before promotion. Do not use local Redis in Azure.

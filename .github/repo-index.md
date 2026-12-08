# Repository index

## Functional areas

- `azure-ai-agents/`: numbered, capability-oriented Foundry notebooks.
- `agent-framework/`: provider, workflow, middleware, context, state, skills and telemetry notebooks.
- `observability-and-evaluations/`: tracing, evaluator and red-team notebooks.
- `hosted-agents/`: small deployable examples for the Responses and Invocations protocols.
- `AgentOps/`: standalone GitOps example with infrastructure and tests.
- `build-and-operate-foundry-agents-half-day/`: original Healthcare Marketplace hosted-agent workshop; four 60-minute core labs (`labs/lab1-hosted-agent-basics` through `lab4-operate-hosted-agents`) and two stretch labs (`stretch5`, `stretch6`).
- `build-and-operate-foundry-agents-1-day/`: one-day hosted-agent route (`1-day-labs/`: Labs 1 -> 4 -> 7, three 2-hour labs + 30-min close = 6.5 hours; timing subject to rehearsal), generated from `build-and-operate-foundry-agents-3-day/` via `tools/sync_one_day_labs.py`.
- `build-and-operate-foundry-agents-3-day/`: canonical three-day hosted-first notebook workshop (`3-day-labs/lab01` through `lab14`: core Labs 1–10 + optional extensions 11–14) and reusable products in `shared/`.
- `byouc/`: use-case specification templates.

## Boundaries and navigation

- Agent navigation and index maintenance: `.github/copilot-instructions.md`, `.github/skills/repo-index/SKILL.md`, and this index.
- Shared line-ending policy: root `.gitattributes` normalizes text to LF; `.vscode/settings.json` defaults new files to LF. `.gitignore` permits these shared settings while excluding other VS Code files.
- Learner setup: `.devcontainer/devcontainer.json`, `.devcontainer/compose.yaml`, `.devcontainer/bootstrap.sh` (runs `build-and-operate-foundry-agents-3-day/tools/preflight.py`), `.env.example`, root `requirements.in` and `requirements.txt`.
- Prerequisite collateral: root `Workshop-Agentic-AI-Immersion-Prerequisites-Datasheet*.pdf`;
  editable ReportLab generators are `scripts/generate_prereq_datasheet.py` and
  `scripts/generate_prereq_datasheet_v2.py`.
- Workshop entry points & customer datasheets:
  - Half-day / original: `build-and-operate-foundry-agents-half-day/README.md`, `SETUP.md`, and `Datasheets/Build-and-Operate-Foundry-Agents-Original-Datasheet.{html,pdf}`.
  - One-day: `build-and-operate-foundry-agents-1-day/README.md`, `SETUP.md`, `1-day-labs/README.md`, and `Datasheets/Build-and-Operate-Foundry-Agents-One-Day-Datasheet.{html,pdf}`.
  - Three-day: `build-and-operate-foundry-agents-3-day/README.md`, `SETUP.md`, `3-day-labs/README.md`, `conventions.md`, `migration-plan.md`, and `Datasheets/Build-and-Operate-Foundry-Agents-Three-Day-Datasheet.{html,pdf}`.
- Half-day implementation (`build-and-operate-foundry-agents-half-day/`): `common/` (data, environment, resilience, naming, state), `data/` (synthetic fixtures), `labs/` (six drivers, regenerated notebooks, and five `hosted*/` packages), `infra/`, `tools/`, `tests/`. Lab 2 conversation history uses Azure Blob/Azurite or files (Redis retained in shared `common/message_store.py`). Lab 4's nested `labs/lab4-operate-hosted-agents/.github/workflows/agent-ci.yml` is an opt-in template.
- Three-day implementation (`build-and-operate-foundry-agents-3-day/`): `common/` (including `notebook_parts.py` scoped checkpoints), `data/`, `3-day-labs/lab01`–`lab14` (one notebook, adjacent `labNN_*.py` source, and `README.md` each), `shared/` (eight reusable product/driver groups, six hosted packages including `shared/hosted-delegation/` for Lab 12; Lab 11 is a terminal Prompt Agent comparison), `infra/`, `tools/`, `tests/` (`test_core_continuity.py`, `test_hosted_delegation.py`, `test_lab4_workflow.py`, `test_split_labs_*`, etc.). `shared/operate-hosted-agents/.github/workflows/agent-ci.yml` is an opt-in template.
- One-day implementation & sync (`build-and-operate-foundry-agents-1-day/`): `tools/sync_one_day_labs.py` generates `1-day-labs/` (`lab01`, `lab04`, `lab07`, isolated `products/`, `lab_helpers.py`, `one_day_parts.py`, `sync-manifest.json`) from sibling `build-and-operate-foundry-agents-3-day/` (`3-day-labs/`, `shared/`, `common/notebook_parts.py`) plus `tools/one_day_setup_finish.py` and `tools/one_day_team_finish.py`. Short Lab 1 is chat-only (no embedding/RAG); Lab 4 folds real Lab 3 local acceptance into deployment; Lab 7 is the MAF multi-agent hosted capstone using synthetic local knowledge. Includes `shared/foundry-project-models/` for Lab 1 `project_setup`, `common/`, `data/`, `infra/`, `tests/test_one_day_labs.py`, and `tools/validate_workshop.py`.
- Hosted model resilience & lifecycle (all three tracks): `common/model_resilience.py` (throttling retries and failed Responses reporting), `common/resource_names.py` (attendee-scoped naming), and `tools/cleanup_workshop.py` (dry-run-first attendee cleanup).
- Workshop infrastructure (each track's `infra/README.md`): independent `privatelink/` (VNet injection, private endpoints/DNS, AMPLS, `troubleshoot-private-endpoint.sh`) and `public-network/` (public hostnames, Entra/RBAC, Key Vault/ACR IPv4 allowlists, mocked tests) Terraform roots sharing the workshop `.env` contract and `post-deploy-validation.sh`; offline variant contracts tested in each track's `tests/test_infra_network_variants.py`.
- Deployment & notebooks: `hosted*/main.py` with minimal pinned requirements matching root `requirements.txt`; `prepare.py` vendors `common/`/`data/`/`skills/`. Edit adjacent `# %%` Python drivers/sources and regenerate notebooks with each track's `tools/py_to_ipynb.py` (LF endings, zero executed outputs).
- Offline checks & CI: `.github/workflows/workshop-validate.yml` watches all three directories and runs `validate_workshop.py` in each:
  - `python build-and-operate-foundry-agents-half-day/tools/validate_workshop.py`
  - `python build-and-operate-foundry-agents-3-day/tools/validate_workshop.py`
  - `python build-and-operate-foundry-agents-1-day/tools/validate_workshop.py` (includes `sync_one_day_labs.py --check` drift verification against `build-and-operate-foundry-agents-3-day/`).
- Shared RBAC setup: `scripts/setup-permissions.ps1` (PowerShell 7 in the dev container).

## Conventions

Use the root Python lock for workstation dependencies. Hosted requirements match its versions but contain only runtime packages.
Azure authentication is Entra-based; no committed credentials. Cloud operations require explicit learner action.
Keep capability notebooks independent from the cumulative use-case track.
Presentation decks and slide-build plans belong outside the runnable lab track.

## Freshness

Baseline: `ec19e83bc42f4a332d46a9b9a4e6a6b0361d0ab9` (after squashing the initial workshop commits).
Pending additions considered: `.gitattributes`, `.vscode/settings.json`,
`.github/skills/repo-index/SKILL.md`, and this index; related updates to `.gitignore`
and `.github/copilot-instructions.md` establish shared LF settings and index startup/maintenance rules.
Updated for the replacement of `foundry-hosted-agents-labs/` with `build-and-operate-foundry-agents/`,
the shared dev-container Redis service, Bash/Python deployment path and offline validation workflow.
Updated for attendee-scoped resource naming, dry-run cleanup, startup Redis configuration and enforced
lab-specific step identifiers in generated walkthrough notebooks.
Updated for optional Azure Blob conversation history and the local Azurite emulator in Lab 2.
Removed the workshop's `deck/` directory on 2026-09-30; runnable lab assets remain in place.
Also removed seven facilitator/authoring documents and the old top-level workshop `infra/`
scaffolding. A self-contained private Standard Agent `infra/` implementation is pending addition;
Lab 4's `infra/README.md`, hosted packaging rules and runnable lab assets remain.
Lab 2 history is limited to Azure Blob/Azurite or files, and Lab 3 uses file-backed session state;
shared Redis remains available to generic store configurations.
Added `build-and-operate-foundry-agents/common/model_resilience.py` for shared hosted-agent rate-limit
handling and Responses failure reporting; updated affected drivers, hosted entry points, and generated notebooks.
Added the two-page Build and Operate Foundry Agents workshop datasheet, Word version, and editable HTML source under
`build-and-operate-foundry-agents/Datasheets/`.
Lab 3 handler-registration and human-approval regression tests are in
`build-and-operate-foundry-agents/tests/test_lab3_workflow.py` (real workflow, offline packet writer and
streaming AgentExecutor graph). Lab 3 designates only the advisor coordinator as the final-output executor;
specialist streaming updates are intermediate outputs.
Baseline for this addition: `e34129302cdfbff4ed1a41defa5c9b930641a5da`; pending structural change considered:
the new Lab 3 regression test file.
Baseline for the lab-alignment documentation pass: `1d7fdc56a41928596ff64b6d2d7efb66a3c89331`.
Pending changes considered: the lab overview, core and stretch READMEs, artifact and infrastructure guidance,
six Python Markdown-cell sources, and their regenerated walkthrough notebooks. No runtime architecture,
dependencies, executable cells, deployment workflow, storage implementation, or artifact contract changed.
Baseline for the sanitized workshop infrastructure addition: `2798ac5d51e00ed6d418d27c5f67dc9a813ba000`.
Pending structural change considered: `build-and-operate-foundry-agents/infra/`, including the deployment
README, ignored local tfvars convention, provider lock, complete Standard Agent resource graph and workshop
environment outputs. This supersedes the registry-coupled draft and its PowerShell-only deployment checks.
Baseline for the post-deployment validator: `15f9fdbca29b5137618ff947009cfa58d45e504f`.
Pending structural change considered: `build-and-operate-foundry-agents/infra/post-deploy-validation.sh`
and its README/index navigation updates.
Pending structural change considered: `build-and-operate-foundry-agents/infra/troubleshoot-private-endpoint.sh`
and its README/index navigation updates.
Parent integration baseline: fork `f6e5d4c092139995b4700bcfe7cf04dfc634ad26` and
parent `a92d5b746a08205c793dc27598c95529f11b0382`.
Added prerequisite PDFs and their two generator scripts; retained the fork's Compose/Bash/PowerShell
setup and newer GitHub CLI lock while adopting the parent's azd `:0` pin and Windows-only dependency markers.
Baseline for the network-variant split: `f6e5d4c092139995b4700bcfe7cf04dfc634ad26`.
Pending structural changes considered: relocation of the previous Terraform root to `infra/privatelink/`,
the parallel `infra/public-network/` root and mocked policy tests, the parent infrastructure selector/state
migration guide and ignore rules, workshop navigation updates and `tests/test_infra_network_variants.py`.
Provider versions and private resource addresses are unchanged; signed Windows checksums are added to locks.
Datasheet baseline: `bdc877cc5283e04b2564955007d08cc6972e571d`.
Added the original workshop's two-page US Letter HTML/PDF pair under `Datasheets/` on 2026-10-13.
Reflects the original hosted-agent sequence, optional prompt/YAML workflow stretch,
Entra/telemetry permissions, optional shared Blob history and local-only pending-state recovery.
No deck or facilitator playbook is present in this workshop revision.
Added delivery copies of the three-day (`d575a5c`, committed enhancement curriculum) and one-day
(`0fda6fe`, Labs 1 -> 4 -> 7) PDFs under the same `Datasheets/` folder on 2026-10-13.
These are collateral copies, not a migration of the main branch's original curriculum.
The one-day delivery copy uses the user-confirmed 2026-10-13 schedule:
three 2-hour labs and a 30-minute close (6.5 hours), with deployment-focused milestones.
Multi-duration split baseline: `bdc877cc5283e04b2564955007d08cc6972e571d` (`main`) plus hosted-first
one-day/three-day curriculum from `0fda6fe971103b843fce466ad2d17f5afbfe4bf5` (`copilot/one-day-foundry-workshop`),
with worktree HTML/PDF datasheets placed in each track's `Datasheets/` folder.
Pending structural changes considered: renamed `build-and-operate-foundry-agents/` to
`build-and-operate-foundry-agents-half-day/`; added sibling `build-and-operate-foundry-agents-3-day/`
and `build-and-operate-foundry-agents-1-day/`; updated `build-and-operate-foundry-agents-1-day/tools/sync_one_day_labs.py`
to sync across sibling directories; updated `.gitignore`, `.env.example`, `.devcontainer/bootstrap.sh`,
`.github/workflows/workshop-validate.yml`, `.github/copilot-instructions.md`, `README.md`, `USE-CASES.md`,
`requirements.in`, and `scripts/setup-permissions.ps1`. All three offline validators pass.

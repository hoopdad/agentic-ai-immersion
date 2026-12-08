# Build and Operate Foundry Agents — One-Day Hosted-Agent Workshop

A focused, notebook-first one-day workshop for healthcare marketplace engineers
building and hosting the **Healthcare Marketplace Concierge** on Microsoft Foundry
with Microsoft Agent Framework (MAF). All participant data is synthetic; hosted
MAF does not require Prompt Agents, Azure AI Search, Blob history, or Lab 6.

Start with [SETUP.md](SETUP.md), read the [use case](USE-CASE.md), and follow the
[one-day route guide](1-day-labs/README.md). Customer collateral is in
[Datasheets/Build-and-Operate-Foundry-Agents-One-Day-Datasheet.html](Datasheets/Build-and-Operate-Foundry-Agents-One-Day-Datasheet.html)
and [Datasheets/Build-and-Operate-Foundry-Agents-One-Day-Datasheet.pdf](Datasheets/Build-and-Operate-Foundry-Agents-One-Day-Datasheet.pdf).
Looking for another format? See the sibling
[three-day full curriculum](../build-and-operate-foundry-agents-3-day/README.md)
or the [half-day original track](../build-and-operate-foundry-agents-half-day/README.md).

Use the repository Python 3.14 dev container and select `/usr/local/bin/python`
as the notebook kernel.

## One-day route: Labs 1 -> 4 -> 7

The one-day track preserves the canonical lab numbers (**1 -> 4 -> 7**) while
delivering a self-contained sequence of three 2-hour labs plus a 30-minute close
(**6.5 hours**, setup and breaks additional; actual timing is subject to live
rehearsal in the approved Azure environment):

| Order | Lab | Planned duration | Outcome | Evidence passed onward |
|---|---|---|---|---|
| 1 | [Lab 1: Project, identity and chat inference](1-day-labs/lab01/lab01_walkthrough.ipynb) | 2 hours | Create an attendee project in an approved Foundry account, deploy a chat model only, and verify inference | `1-day-labs/artifacts/lab1/part_b.json`, `project.json`, and root `.env` configuration |
| 2 | [Lab 4: Build, test, deploy, and invoke a hosted agent](1-day-labs/lab04/lab04_walkthrough.ipynb) | 2 hours | Complete real local tool/policy acceptance (no separate Lab 3 needed), deploy the tested Responses product, and invoke a pinned active version | `1-day-labs/artifacts/lab2/part_a.json`, `part_b.json`, `hosted.json`, transcripts |
| 3 | [Lab 7: Build and host a multi-agent team](1-day-labs/lab07/lab07_walkthrough.ipynb) | 2 hours | Inspect the MAF specialist graph, add model-based routing, explicitly approve a local packet, and deploy and approve the edited team in Foundry (capstone) | `1-day-labs/artifacts/lab4/part_a.json` (`one-day-team`), `team_acceptance.json`, `handoff_packets/` |
| — | Close: Evidence and cleanup | 30 minutes | Review accepted outcomes and run attendee-scoped resource cleanup with the facilitator | Reviewed cleanup of attendee-owned resources |

One-day Lab 1 combines identity/project setup and verified chat deployment; it
has no standalone Lab 2 and provisions no embedding model or RAG setup. Lab 4
folds in local typed-tool and compliance acceptance before cloud deployment.
Lab 7 builds and hosts a separate MAF workflow service using synthetic local
knowledge behind the Foundry Responses endpoint.

## Where things run

| Runtime | Responsibility |
|---|---|
| Learner notebook in the repository dev container | Editable configuration, authentication, provisioning, local process lifecycle, deployment, invocation, and checkpoint inspection |
| Microsoft Foundry | Project, chat model deployment, versioned hosted agents, and managed containers |
| Deployed Python product code | `1-day-labs/products/*/hosted/main.py` and pinned runtime dependencies; the notebook runs the same code locally on port 8088 before deployment |

**Notebook = the learner's cockpit; hosted Python = the product.** Run only the
walkthrough notebooks in fresh Python 3.14 kernels. Stop notebook-owned hosts
before switching labs; tracks share the repository-root `.env`, model quota, and
local port 8088, so do not run sibling tracks concurrently in one workspace.

## State, guardrails, and infrastructure

Every agent enforces the shared compliance block: no plan recommendation or
ranking, no medical advice, data minimization, grounded facts, and licensed-advisor
handoff for judgment. Lab 7's file-backed pending state supports single-instance
local review, not distributed resume, cross-replica continuity, or production
advisor authorization. Sample gates provide acceptance evidence, not production
compliance certification.

Administrators provisioning a complete workshop environment choose an independent
Terraform root through [`infra/README.md`](infra/README.md):
[`privatelink/`](infra/privatelink/README.md) deploys private endpoints, private
DNS, and virtual networking; [`public-network/`](infra/public-network/README.md)
uses public Foundry/data-service endpoints with Entra/RBAC and IP-restricted Key
Vault and ACR. Keep each deployment's state separate; infrastructure provisioning
is an administrator task, not a learner notebook action.

## Author synchronization and offline validation

Canonical curriculum sources live in the sibling
[`build-and-operate-foundry-agents-3-day`](../build-and-operate-foundry-agents-3-day/README.md)
directory (`3-day-labs/` and `shared/`). Everything under `1-day-labs/`—notebooks,
adjacent cell sources, guides, helpers, and isolated editable product copies—is
generated from those canonical sources by `tools/sync_one_day_labs.py`.

From the repository root, in the author environment:

```bash
python build-and-operate-foundry-agents-1-day/tools/sync_one_day_labs.py
python build-and-operate-foundry-agents-1-day/tools/sync_one_day_labs.py --check
```

Default sync refuses to overwrite locally modified generated files, including
learner edits; archive edits before deliberately using `--overwrite`. `--check`
is read-only and detects upstream drift or local edits. Never sync during live
delivery.

To run offline workshop validation from the repository root (checks notebook/source
parity, step IDs, pinned requirements, helper self-tests, three-day sync parity,
unit and infrastructure-contract tests, and both hosted package snapshots in a
temporary sandbox without authenticating or deploying Azure):

```bash
python build-and-operate-foundry-agents-1-day/tools/validate_workshop.py
```

To run only the dependency-free Terraform network-variant contract tests:

```bash
python -m unittest discover -s build-and-operate-foundry-agents-1-day/tests -p test_infra_network_variants.py -v
```

Offline validation makes no live Azure claim. Rehearse the notebooks against the
approved Azure account, model quota, RBAC, and network path before delivery.

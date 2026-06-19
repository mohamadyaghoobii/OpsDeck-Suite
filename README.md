# OpsDeck Suite

OpsDeck Suite is a unified DevOps and DevSecOps review platform for engineering teams. It brings Kubernetes, container builds, CI/CD pipelines, infrastructure-as-code, secrets, and dependency reviews into one product workspace — with a shared finding schema, transparent risk scoring, remediation guidance, and exportable reports.

It is the integrated platform layer that sits on top of the standalone modules in the OpsDeck ecosystem. It is **not** a single scanner: it is the unified control plane where teams create projects, run reviews across engineering domains, see findings in one place, prioritize risk, and generate reports.

![OpsDeck Suite dashboard](docs/images/opsdeck-suite-dashboard.svg)

## Why this exists

DevOps and DevSecOps teams review Kubernetes YAML, Dockerfiles, CI/CD pipelines, Terraform, dependency manifests, and secrets with a different tool for each domain. The findings live in different formats, scoring is inconsistent, and there is no single view of operational risk.

OpsDeck Suite provides one surface for all of those reviews:

- **DevSecOps review** across five engineering domains today
- **Operational readiness** and reliability checks, not just vulnerabilities
- **Risk visibility** through a unified score, grade, and severity breakdown
- **Engineering guardrails** with deterministic, local-first analysis
- **Remediation workflow** with per-finding impact, fixes, and safer examples
- **Reporting** via Markdown and HTML export

The repository is focused on the integrated product experience. It preserves the standalone module concepts but presents them through a single workflow.

## What it reviews

| Domain | Module | Status |
| --- | --- | --- |
| Platform control room | OpsDeck Core | Active |
| Kubernetes manifests | Podscope | Active |
| Dockerfiles and container builds | Dockyard | Active |
| CI/CD pipelines | Gatehouse | Active |
| Terraform and IaC | Stacklint | Active |
| Secrets and dependencies | Tracepack | Active |
| Observability and runbook readiness | Signalbook | Experimental (embedded) |
| Cloud posture | Cloud Posture Lite | Experimental (embedded) |
| Executive and technical reports | Report Builder | Planned |

Eight standalone repositories feed this platform. Their analyzer concepts are ported into OpsDeck Suite as clean embedded adapters behind a unified schema; the same adapter layer is designed to call the standalone module APIs in external mode later. The five core review modules plus Signalbook and Cloud Posture Lite run today as embedded analyzers; Report Builder maps to the built-in report engine.

![Review modules](docs/images/opsdeck-suite-modules.svg)

## Product experience

The frontend is a multi-route SaaS-style app with sidebar navigation:

- **Overview** — risk dashboard, recent runs, module status
- **Projects** — lightweight local workspace model
- **Analyze** — input editor, module selector, sample loader, scored result
- **Modules** — full catalog with rules, examples, and integration mode
- **Findings** — unified, filterable, searchable findings queue with a detail drawer
- **Reports** — Markdown report preview, copy, and download
- **Integrations** — live integration contract and example webhook payload
- **Settings** — runtime status, scoring model, and local data controls

## Architecture

![Architecture](docs/images/opsdeck-suite-architecture.svg)

The MVP uses embedded deterministic analyzers so the platform runs locally without external services. The same unified schema is designed to back module APIs or workers later.

![Unified review flow](docs/images/opsdeck-suite-flow.svg)

```text
Next.js Frontend
        |
FastAPI Backend  (/api/analyze, /api/report, /api/integration/schema, /api/ai)
        |
Orchestrator     (auto-routing, scoring, redaction, reporting)
        |
Embedded analyzers: Podscope | Dockyard | Gatehouse | Stacklint | Tracepack
```

## Repository structure

```text
opsdeck-suite
├── apps/api
│   ├── app
│   │   ├── api/routes.py
│   │   ├── core/settings.py
│   │   ├── services/        analyzers, detection, orchestrator, scoring, reporting, ai, redaction
│   │   └── schemas.py
│   ├── tests
│   └── requirements.txt
├── apps/web
│   ├── app/                 overview, analyze, modules, findings, reports, integrations, projects, settings
│   ├── components/
│   ├── lib/                 api client, store, formatting
│   └── package.json
├── examples/                risky and hardened demo files for every module
├── docs/images/             local SVG assets
├── docs/integrations/       example CI quality-gate workflow
├── docker-compose.yml
└── README.md
```

## Quick start with Docker Compose

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8080

## Backend manual setup

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

On Windows PowerShell:

```powershell
cd apps/api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

## Frontend manual setup

```bash
cd apps/web
npm install
npm run dev
```

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /health | Liveness check |
| GET | /ready | Readiness check and AI provider status |
| GET | /api/modules | Module registry and categories |
| GET | /api/rules | Rule registry |
| GET | /api/examples | Local demo examples |
| POST | /api/analyze | Run a unified review |
| POST | /api/analyze/batch | Multi-file run with a merged risk score |
| POST | /api/report/markdown | Export a Markdown report |
| POST | /api/report/html | Export an HTML report |
| POST | /api/ai/summarize | Optional AI executive summary (disabled by default) |
| POST | /api/ai/remediate | Optional AI remediation guidance (disabled by default) |
| GET | /api/integration/schema | Stable integration contract |

### Example API usage

```bash
curl -X POST http://localhost:8080/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "module": "auto",
    "filename": "deployment.yaml",
    "project_name": "payments-platform",
    "content": "apiVersion: v1\nkind: Pod\nspec:\n  containers:\n  - name: app\n    image: nginx:latest\n    securityContext:\n      privileged: true"
  }'
```

`POST /api/analyze` accepts `module`, `content`, `filename`, `input_type`, `project_name`, `environment`, `strict_mode`, `categories`, and `tags`. It returns a `run_id`, `module`, `module_name`, `score`, `grade`, `grade_explanation`, `summary`, detected `input_type`, `resources`, `findings`, `severity_counts`, `category_counts`, `module_counts`, `top_risks`, and `recommended_next_steps`.

## Unified finding schema

Every module emits the same finding shape:

```text
id, rule_id, module, module_name, title, severity, status, category, priority,
resource_type, resource_name, file_path, line, field_path, evidence,
description, impact, remediation, safer_example, confidence, references, tags
```

- **Severity:** `critical`, `high`, `medium`, `low`, `info`
- **Status:** `fail`, `warn`, `pass`, `info`
- **Priority:** `P1`–`P4`, derived from severity
- **Categories** include Kubernetes, Container Build, CI/CD, Infrastructure-as-Code, Secrets, Dependency Hygiene, Supply Chain, IAM & Permissions, Network Exposure, Storage, Runtime Security, Reliability, Observability, State & Workflow, Cloud Posture, and Reporting.

## Scoring model

The score starts at 100 and subtracts a severity penalty weighted by each finding's confidence.

| Severity | Base penalty |
| --- | --- |
| Critical | 25 |
| High | 15 |
| Medium | 8 |
| Low | 3 |
| Info | 0 |

| Score | Grade |
| --- | --- |
| 90–100 | A |
| 80–89 | B |
| 70–79 | C |
| 60–69 | D |
| Below 60 | F |

The API returns a `grade_explanation`, severity/category/module counts, and `top_risks`, so the score is transparent in both the API and the UI.

## Reports

`POST /api/report/markdown` produces a report with the project name, date, module, overall score and grade, executive summary, severity and category summaries, top critical/high findings, technical findings with remediation and safer examples, a remediation roadmap, and a module-metadata appendix. The Reports page renders a preview with copy and download. An HTML report is available via `POST /api/report/html`. PDF export is on the roadmap.

## Optional AI features

AI is **disabled by default** (`AI_PROVIDER=none`) and deterministic analysis works fully without it. A provider abstraction is prepared for `none`, `openai`, `anthropic`, and `local`. When AI is off, `/api/ai/*` returns deterministic, locally generated text.

Security rule: secret-like evidence is redacted before output, and Tracepack evidence is always redacted before any AI provider call. No real secrets or API keys are stored in this repository.

## Integration contract

`GET /api/integration/schema` documents the stable JSON contract for ingestion, including the analyze request fields, finding fields, result fields, severity/status values, and an example `run.completed` webhook payload. The current integration mode is **embedded**; the same contract is designed to back future module APIs and workers without changing consumers.

Planned integrations include GitHub Actions, GitLab CI, Jenkins, Terraform Cloud, Atlantis, Spacelift, Kubernetes admission review, Slack, Jira, Linear, SIEM/SOAR, webhooks, OpsDeck Core, and external scanners such as Checkov, tfsec, Trivy, Syft, Grype, Semgrep, GitGuardian, Gitleaks, CycloneDX, SPDX, OPA, and Conftest.

A copy-paste GitHub Actions quality gate that calls `/api/analyze` and fails the build below a score threshold lives at [docs/integrations/github-actions-example.yml](docs/integrations/github-actions-example.yml).

## Examples

The `examples/` directory contains safe, risky-versus-hardened demo files for every active module:

```text
podscope-risky.yaml            podscope-hardened.yaml
dockyard-risky.Dockerfile      dockyard-hardened.Dockerfile
gatehouse-risky-github-actions.yml   gatehouse-hardened-github-actions.yml
stacklint-risky-terraform.tf   stacklint-hardened-terraform.tf
tracepack-risky-env.env        tracepack-hardened-env.example
tracepack-risky-package.json
signalbook-risky-alerts.yml    signalbook-hardened-alerts.yml
cloud-posture-risky-aws.json   cloud-posture-hardened-aws.json
```

The Analyze page loads these from `GET /api/examples`.

## Testing

Backend:

```bash
cd apps/api
python -m compileall app
pytest
```

Frontend:

```bash
cd apps/web
npm install
npm run typecheck
npm run build
```

Docker:

```bash
docker compose config
docker compose up --build
```

### End-to-end check

With both services running, an end-to-end smoke test is: open the app, load a sample on the Analyze page, run the analysis, confirm the score and findings appear, open a finding in the drawer, generate and download a report, then switch modules and run a second analysis.

## Roadmap

- Persistent projects and runs in PostgreSQL
- Authentication, organizations, and team workspaces
- Run history and risk trends over time
- A single merge-risk score across Kubernetes, Dockerfile, CI/CD, IaC, and dependencies
- GitHub PR review app with inline comments
- Module connector layer for standalone module APIs and workers
- Webhook ingestion and Slack/Jira/Linear delivery
- Signalbook observability and runbook readiness
- Cloud Posture Lite connector
- Report Builder with HTML and PDF output
- Optional AI remediation with safe redaction
- Plugin-based custom analyzers

## Product direction

OpsDeck Suite is positioned to become the front door for DevOps and DevSecOps reviews:

- A single **merge-risk score** that combines every domain a change touches
- A **PR review layer** that runs before production and explains what to fix first
- **Risk trends** and comparisons across teams, projects, and environments
- An **orchestration layer** that integrates external scanners rather than replacing them
- A **local-first** experience today that can grow into multi-tenant SaaS

## Security notes

- Deterministic analysis runs locally with no external calls.
- No real secrets or API keys are included; demo files are safe.
- Secret-like evidence is redacted before output.
- AI is opt-in and off by default.
- The frontend is not a security boundary; production deployments should add authentication, authorization, rate limits, and audit logs.

## Contributing

1. Keep analyzers deterministic and the finding schema stable.
2. Add new rules to the registry in `apps/api/app/services/modules.py` and the matching analyzer.
3. Add backend tests in `apps/api/tests` and keep `npm run typecheck` and `npm run build` green.
4. Use the existing product language and avoid placeholder or unfinished content.
```

# OpsDeck Suite

OpsDeck Suite is the final integrated DevOps and DevSecOps platform layer for the modular product ecosystem around OpsDeck Core.

It brings together the current review modules into one product-style web experience:

- Podscope for Kubernetes manifest review
- Dockyard for Dockerfile and container build review
- Gatehouse for CI/CD pipeline review
- Stacklint for Terraform, Docker Compose, and IaC review
- Tracepack for secrets, dependencies, and lightweight SBOM review
- Signalbook, Cloud Posture, and Report Builder as planned expansion modules

The goal is to provide one interface where teams can paste configuration, select a module, run analysis, review findings, and export a structured result that can later be connected to the standalone module APIs.

![OpsDeck Suite dashboard](docs/images/opsdeck-suite-dashboard.svg)

## Why this exists

DevOps and DevSecOps teams often review Kubernetes YAML, Dockerfiles, CI/CD pipelines, Terraform, dependency manifests, and secrets with separate tools. OpsDeck Suite provides a unified control plane for those checks.

This repository is intentionally focused on integration and product experience. It does not replace the standalone modules. Instead, it defines the unified UI, shared finding schema, module registry, API contract, and report flow that can later connect to each module as a service.

## Current capabilities

- Unified module registry
- Unified analyzer API
- Auto detection for common inputs
- Deterministic review logic for the first five review modules
- Severity and category counts
- Risk score and grade
- Markdown report export
- Integration schema endpoint
- Polished Next.js frontend scaffold
- FastAPI backend scaffold
- Local demo examples

## Included modules

| Module | Status | Purpose |
| --- | --- | --- |
| OpsDeck Core | Active | Projects, runs, findings, and platform overview |
| Podscope | Active | Kubernetes manifest review |
| Dockyard | Active | Dockerfile and container build review |
| Gatehouse | Active | CI/CD pipeline review |
| Stacklint | Active | Terraform, Docker Compose, and IaC review |
| Tracepack | Active | Secrets, dependencies, and lightweight SBOM review |
| Signalbook | Planned | Observability, alerts, SLOs, incidents, and runbooks |
| Cloud Posture Lite | Planned | Lightweight cloud configuration review |
| Report Builder | Planned | Executive and technical report generation |

## Architecture

![OpsDeck Suite flow](docs/images/opsdeck-suite-flow.svg)

The MVP uses embedded deterministic analyzers so the platform can run locally without external services.

Later production architecture:

```text
OpsDeck Suite Frontend
        |
OpsDeck Suite API
        |
Module Connector Layer
        |
Podscope API | Dockyard API | Gatehouse API | Stacklint API | Tracepack API
        |
Shared findings, runs, projects, reports, and integrations
```

## Repository structure

```text
opsdeck-suite
├── apps/api
│   ├── app
│   │   ├── api
│   │   ├── core
│   │   ├── services
│   │   └── schemas.py
│   ├── tests
│   └── requirements.txt
├── apps/web
│   ├── app
│   ├── components
│   ├── lib
│   └── package.json
├── examples
├── docs/images
├── docker-compose.yml
└── README.md
```

## Quick start with Docker Compose

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:3000
```

Backend:

```text
http://localhost:8080
```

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
| GET | /ready | Readiness check |
| GET | /api/modules | Module registry |
| GET | /api/rules | Rule registry |
| GET | /api/examples | Local examples |
| POST | /api/analyze | Run a unified review |
| POST | /api/report/markdown | Export markdown report |
| GET | /api/integration/schema | Stable integration contract |

## Example API usage

```bash
curl -X POST http://localhost:8080/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"module":"auto","filename":"deployment.yaml","project_name":"demo","content":"apiVersion: v1\nkind: Pod\nspec:\n  containers:\n  - name: app\n    image: nginx:latest\n    securityContext:\n      privileged: true"}'
```

## Unified finding schema

Each finding includes:

- id
- title
- module
- severity
- status
- category
- resource
- location
- evidence
- description
- impact
- remediation
- safer_example
- confidence

Severity values:

- critical
- high
- medium
- low
- info

Status values:

- fail
- warn
- pass
- info

## Scoring model

The score starts at 100 and subtracts points based on severity and confidence.

| Severity | Base penalty |
| --- | --- |
| Critical | 25 |
| High | 15 |
| Medium | 8 |
| Low | 3 |
| Info | 0 |

Grades:

| Score | Grade |
| --- | --- |
| 90-100 | A |
| 75-89 | B |
| 60-74 | C |
| 40-59 | D |
| 0-39 | F |

## Integration plan

This platform can later connect to the standalone repositories through a connector layer:

- Podscope can own Kubernetes review depth
- Dockyard can own Dockerfile review depth
- Gatehouse can own pipeline review depth
- Stacklint can own IaC review depth
- Tracepack can own secret and dependency review depth
- OpsDeck Core can own projects, users, runs, history, and findings
- Report Builder can own final HTML, Markdown, and PDF output

The endpoint `/api/integration/schema` documents the stable JSON contract for future ingestion.

## Roadmap

- Add persistent projects and runs
- Add authentication and workspace boundaries
- Add database-backed history
- Add module connector configuration
- Add webhook ingestion
- Add PR comment output
- Add report builder
- Add Signalbook runbook generation
- Add Cloud Posture Lite connector
- Add optional AI remediation layer with safe redaction
- Add RBAC and audit logs

## Security notes

- The demo analyzer is deterministic and local
- No real secrets are included
- Secret-like evidence is redacted before output
- The frontend should not be used as a security boundary
- Production deployments should add authentication, authorization, rate limits, and audit logs

## Testing

Backend:

```bash
cd apps/api
pytest
```

Python syntax:

```bash
python -m compileall app
```

Frontend:

```bash
cd apps/web
npm install
npm run typecheck
npm run build
```

Docker validation:

```bash
docker compose config
```

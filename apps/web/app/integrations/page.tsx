"use client"

import { useEffect, useState } from "react"
import { getIntegrationSchema, type IntegrationSchema } from "../../lib/api"
import { PageHeader, Spinner } from "../../components/ui"

const PLANNED = [
  { group: "Source & CI/CD", items: ["GitHub Actions", "GitLab CI", "Jenkins", "Atlantis", "Spacelift", "Terraform Cloud"] },
  { group: "Runtime & Policy", items: ["Kubernetes admission review", "Webhooks", "OpsDeck Core"] },
  { group: "Workflow & Alerting", items: ["Slack", "Jira", "Linear", "SIEM / SOAR"] },
  { group: "External scanners", items: ["Checkov", "tfsec", "Trivy", "Syft", "Grype", "Semgrep", "GitGuardian", "Gitleaks", "CycloneDX", "SPDX", "OPA", "Conftest"] },
]

export default function IntegrationsPage() {
  const [schema, setSchema] = useState<IntegrationSchema | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getIntegrationSchema().then(setSchema).catch(() => setError("Could not load the integration schema."))
  }, [])

  const webhook = (schema?.webhook_example as Record<string, unknown>) ?? null

  return (
    <div>
      <PageHeader
        eyebrow="Integrations"
        title="Integration-ready by design"
        description="OpsDeck Suite exposes a stable JSON contract so runs and findings can flow into pipelines, ticketing, chat, and external scanners. The contract below is served live from the API."
      />

      <div className="callout" style={{ marginBottom: 18 }}>
        Integration mode is currently <strong>embedded</strong>. Active modules run as local deterministic analyzers; the same schema will back future module APIs and workers without changing consumers.
      </div>

      <div className="grid cols-2">
        <section className="panel">
          <div className="panel-title"><h2>Stable contract</h2><span className="eyebrow">GET /api/integration/schema</span></div>
          {error ? <div className="error-box">{error}</div> : null}
          {!schema && !error ? <Spinner label="Loading schema…" /> : null}
          {schema ? <div className="report-preview">{JSON.stringify(schema, null, 2)}</div> : null}
        </section>

        <section className="panel">
          <div className="panel-title"><h2>Example webhook payload</h2><span className="eyebrow">run.completed</span></div>
          {webhook ? (
            <div className="report-preview">{JSON.stringify(webhook, null, 2)}</div>
          ) : (
            <Spinner label="Loading…" />
          )}
        </section>
      </div>

      <section className="panel section-gap">
        <div className="panel-title"><h2>CI/CD quality gate</h2><span className="eyebrow">github actions</span></div>
        <p className="muted-text" style={{ marginBottom: 12 }}>
          Call <code>/api/analyze</code> from a pipeline and fail the build when the score drops below a threshold.
          A copy-paste workflow lives at <code>docs/integrations/github-actions-example.yml</code>.
        </p>
        <div className="report-preview">{`- name: Review Dockerfile with OpsDeck Suite
  run: |
    score=$(curl -fsS -X POST "$OPSDECK_API/api/analyze" \\
      -H "Content-Type: application/json" \\
      -d "$(jq -Rn --arg c "$(cat Dockerfile)" '{module:"auto",content:$c}')" \\
      | jq '.score')
    if [ "$score" -lt 70 ]; then exit 1; fi`}</div>
      </section>

      <section className="panel section-gap">
        <div className="panel-title"><h2>Planned integrations</h2><span className="chip muted">roadmap</span></div>
        <div className="grid cols-4">
          {PLANNED.map((group) => (
            <div key={group.group} className="stat-card">
              <span className="stat-label">{group.group}</span>
              <div className="tag-list" style={{ marginTop: 6 }}>
                {group.items.map((item) => <span key={item} className="chip muted">{item}</span>)}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}

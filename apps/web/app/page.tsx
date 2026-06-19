"use client"

import { useMemo, useState } from "react"
import { analyzeModule, type AnalyzeResult } from "../lib/api"
import { FindingCard } from "../components/FindingCard"
import { MetricCard } from "../components/MetricCard"
import { ModuleCard } from "../components/ModuleCard"

const modules = [
  { id: "auto", name: "Auto Detect", description: "Let OpsDeck pick the module" },
  { id: "podscope", name: "Podscope", description: "Kubernetes manifest review" },
  { id: "dockyard", name: "Dockyard", description: "Dockerfile and build review" },
  { id: "gatehouse", name: "Gatehouse", description: "CI/CD pipeline review" },
  { id: "stacklint", name: "Stacklint", description: "Terraform and IaC review" },
  { id: "tracepack", name: "Tracepack", description: "Secrets and dependency review" }
]

const samples: Record<string, { filename: string; content: string }> = {
  podscope: {
    filename: "deployment.yaml",
    content: `apiVersion: v1
kind: Pod
metadata:
  name: risky
spec:
  hostNetwork: true
  containers:
    - name: app
      image: nginx:latest
      securityContext:
        privileged: true`
  },
  dockyard: {
    filename: "Dockerfile",
    content: `FROM node:latest
RUN curl https://example.invalid/install.sh | sh
CMD ["node", "server.js"]`
  },
  gatehouse: {
    filename: "workflow.yml",
    content: `name: ci
on: pull_request_target
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: echo $SECRET_TOKEN`
  },
  stacklint: {
    filename: "main.tf",
    content: `resource "aws_db_instance" "main" {
  publicly_accessible = true
}
resource "aws_security_group" "ssh" {
  ingress {
    from_port = 22
    to_port = 22
    cidr_blocks = ["0.0.0.0/0"]
  }
}`
  },
  tracepack: {
    filename: ".env",
    content: `API_TOKEN=demo_token_1234567890abcdef
requests>=2.0`
  }
}

export default function Home() {
  const [module, setModule] = useState("auto")
  const [filename, setFilename] = useState("deployment.yaml")
  const [content, setContent] = useState(samples.podscope.content)
  const [result, setResult] = useState<AnalyzeResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const findingCount = result?.findings.length || 0
  const categoryCount = useMemo(() => Object.keys(result?.category_counts || {}).length, [result])

  async function runAnalysis() {
    setLoading(true)
    setError(null)
    try {
      const next = await analyzeModule(module, content, filename)
      setResult(next)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed")
    } finally {
      setLoading(false)
    }
  }

  function loadSample(id: string) {
    const sample = samples[id]
    if (sample) {
      setModule(id)
      setFilename(sample.filename)
      setContent(sample.content)
      setResult(null)
    }
  }

  return (
    <main className="page">
      <section className="hero">
        <div>
          <span className="eyebrow">OpsDeck final platform</span>
          <h1>One DevSecOps review surface for every config that ships.</h1>
          <p>Analyze Kubernetes, Dockerfiles, CI/CD pipelines, Terraform, secrets, and dependency manifests from a single product interface.</p>
        </div>
        <div className="hero-card">
          <strong>Integrated modules</strong>
          <span>Podscope · Dockyard · Gatehouse · Stacklint · Tracepack</span>
        </div>
      </section>

      <section className="module-grid">
        {modules.map((item) => (
          <ModuleCard key={item.id} name={item.name} module={item.id} description={item.description} active={module === item.id} onSelect={() => setModule(item.id)} />
        ))}
      </section>

      <section className="workspace">
        <div className="panel editor-panel">
          <div className="panel-head">
            <div>
              <span className="eyebrow">Analyzer</span>
              <h2>Paste config and run review</h2>
            </div>
            <button className="primary" onClick={runAnalysis} disabled={loading}>{loading ? "Analyzing" : "Analyze"}</button>
          </div>
          <div className="input-row">
            <input value={filename} onChange={(event) => setFilename(event.target.value)} placeholder="filename" />
            <select value={module} onChange={(event) => setModule(event.target.value)}>
              {modules.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
            </select>
          </div>
          <textarea value={content} onChange={(event) => setContent(event.target.value)} spellCheck={false} />
          <div className="sample-row">
            {Object.keys(samples).map((id) => <button key={id} onClick={() => loadSample(id)}>{id}</button>)}
          </div>
          {error ? <div className="error-box">{error}</div> : null}
        </div>

        <div className="panel result-panel">
          <div className="panel-head">
            <div>
              <span className="eyebrow">Result</span>
              <h2>{result ? `${result.module} review` : "Waiting for analysis"}</h2>
            </div>
            <span className="grade">{result?.grade || "-"}</span>
          </div>
          <div className="metrics">
            <MetricCard label="Score" value={result?.score ?? "-"} detail="Unified risk score" />
            <MetricCard label="Findings" value={findingCount} detail="Deterministic matches" />
            <MetricCard label="Categories" value={categoryCount} detail="Risk groups" />
          </div>
          <p className="summary">{result?.summary || "Run an analysis to see severity counts, affected resources, remediation, and next steps."}</p>
          {result ? (
            <div className="next-steps">
              <strong>Next steps</strong>
              {result.recommended_next_steps.map((step) => <span key={step}>{step}</span>)}
            </div>
          ) : null}
        </div>
      </section>

      <section className="panel findings-panel">
        <div className="panel-head">
          <div>
            <span className="eyebrow">Findings</span>
            <h2>Actionable remediation queue</h2>
          </div>
        </div>
        {result && result.findings.length ? (
          <div className="findings-list">
            {result.findings.map((item, index) => <FindingCard key={`${item.id}-${index}`} finding={item} />)}
          </div>
        ) : (
          <div className="empty-state">No findings yet. Load a sample or paste your own config.</div>
        )}
      </section>
    </main>
  )
}

"use client"

import Link from "next/link"
import { useSearchParams } from "next/navigation"
import { Suspense, useEffect, useMemo, useState } from "react"
import { analyze, getExamples, type AnalyzeResult, type ExampleFile, type Finding } from "../../lib/api"
import { SEVERITY_RANK } from "../../lib/format"
import { useStore } from "../../lib/store"
import { Icon } from "../../components/Icon"
import { FindingDrawer } from "../../components/FindingDrawer"
import { FindingRow } from "../../components/FindingRow"
import { CountBars, EmptyState, PageHeader, ScoreRing, SeverityBar, SeverityLegend, Spinner } from "../../components/ui"

const MODULE_OPTIONS = [
  { id: "auto", label: "Auto detect" },
  { id: "podscope", label: "Podscope · Kubernetes" },
  { id: "dockyard", label: "Dockyard · Containers" },
  { id: "gatehouse", label: "Gatehouse · CI/CD" },
  { id: "stacklint", label: "Stacklint · IaC" },
  { id: "tracepack", label: "Tracepack · Secrets & Deps" },
  { id: "signalbook", label: "Signalbook · Observability" },
  { id: "cloudposture", label: "Cloud Posture Lite · Cloud" },
]

function AnalyzeInner() {
  const params = useSearchParams()
  const { activeProject, recordRun } = useStore()

  const [module, setModule] = useState(params.get("module") || "auto")
  const [filename, setFilename] = useState("deployment.yaml")
  const [content, setContent] = useState("")
  const [examples, setExamples] = useState<ExampleFile[]>([])
  const [result, setResult] = useState<AnalyzeResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [selected, setSelected] = useState<Finding | null>(null)

  useEffect(() => {
    getExamples().then((data) => {
      setExamples(data.examples)
      const first = data.examples.find((ex) => ex.profile === "risky") || data.examples[0]
      if (first && !content) {
        setFilename(first.name)
        setContent(first.content)
      }
    }).catch(() => setError("Could not reach the API at the configured base URL."))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const sortedFindings = useMemo(() => {
    if (!result) return []
    return [...result.findings].sort((a, b) => SEVERITY_RANK[a.severity] - SEVERITY_RANK[b.severity])
  }, [result])

  async function run() {
    if (!content.trim()) {
      setError("Add some configuration before running an analysis.")
      return
    }
    setLoading(true)
    setError(null)
    try {
      const next = await analyze({
        module,
        content,
        filename,
        project_name: activeProject?.name,
        environment: activeProject?.environment,
      })
      setResult(next)
      recordRun(next)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed.")
    } finally {
      setLoading(false)
    }
  }

  function loadExample(example: ExampleFile) {
    setModule(example.module)
    setFilename(example.name)
    setContent(example.content)
    setResult(null)
    setError(null)
  }

  return (
    <div>
      <PageHeader
        eyebrow="Analyzer"
        title="Run a unified review"
        description="Paste a config or load a sample, pick a module (or let OpsDeck route automatically), and get a scored, prioritized findings queue."
        actions={
          result ? (
            <Link href="/reports" className="ghost-btn"><Icon name="reports" className="btn-icon" /> Open report</Link>
          ) : null
        }
      />

      <div className="analyze-grid">
        <section className="panel">
          <div className="editor-toolbar">
            <div className="field">
              <label htmlFor="filename">Filename</label>
              <input id="filename" value={filename} onChange={(e) => setFilename(e.target.value)} placeholder="deployment.yaml" />
            </div>
            <div className="field">
              <label htmlFor="module">Module</label>
              <select id="module" value={module} onChange={(e) => setModule(e.target.value)}>
                {MODULE_OPTIONS.map((opt) => <option key={opt.id} value={opt.id}>{opt.label}</option>)}
              </select>
            </div>
          </div>
          <textarea
            className="code-area"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            spellCheck={false}
            placeholder="Paste Kubernetes YAML, a Dockerfile, a pipeline, Terraform, a package.json, or an .env file…"
          />
          <div className="sample-row">
            {examples.map((ex) => (
              <button key={ex.name} className="sample-chip" onClick={() => loadExample(ex)}>
                {ex.name}<span className="tag">{ex.profile}</span>
              </button>
            ))}
          </div>
          {error ? <div className="error-box">{error}</div> : null}
          <div style={{ marginTop: 16, display: "flex", gap: 10 }}>
            <button className="solid-btn" onClick={run} disabled={loading}>
              <Icon name="bolt" className="btn-icon" />
              {loading ? "Analyzing…" : "Analyze"}
            </button>
            <button className="ghost-btn" onClick={() => { setContent(""); setResult(null) }} disabled={loading}>Clear</button>
          </div>
        </section>

        <section className="panel">
          <div className="panel-title">
            <h2>{result ? `${result.module_name} review` : "Result"}</h2>
            {result ? <span className="chip muted">{result.input_type}</span> : null}
          </div>
          {loading ? (
            <Spinner label="Running deterministic analysis…" />
          ) : result ? (
            <>
              <div className="result-summary">
                <ScoreRing score={result.score} grade={result.grade} />
                <p>{result.summary}</p>
              </div>
              <div style={{ margin: "18px 0 4px" }}>
                <SeverityBar counts={result.severity_counts} />
                <SeverityLegend counts={result.severity_counts} />
              </div>
              {result.top_risks.length ? (
                <div className="section-gap">
                  <span className="eyebrow">Top risks</span>
                  <ul className="next-steps">
                    {result.top_risks.slice(0, 4).map((risk) => (
                      <li key={risk.rule_id}>{risk.title} <span className="chip muted" style={{ marginLeft: "auto" }}>{risk.severity}</span></li>
                    ))}
                  </ul>
                </div>
              ) : null}
              <div className="section-gap">
                <span className="eyebrow">Recommended next steps</span>
                <ul className="next-steps">
                  {result.recommended_next_steps.map((step) => <li key={step}>{step}</li>)}
                </ul>
              </div>
            </>
          ) : (
            <EmptyState title="Waiting for analysis" description="Run a review to see the score, severity mix, top risks, and remediation guidance." />
          )}
        </section>
      </div>

      {result && result.findings.length ? (
        <div className="grid cols-2 section-gap">
          <section className="panel">
            <div className="panel-title"><h2>Category breakdown</h2><span className="eyebrow">by risk area</span></div>
            <CountBars counts={result.category_counts} accent="var(--accent)" />
          </section>
          <section className="panel">
            <div className="panel-title"><h2>Module breakdown</h2><span className="eyebrow">by analyzer</span></div>
            <CountBars counts={result.module_counts} accent="var(--brand-2)" />
          </section>
        </div>
      ) : null}

      <section className="panel section-gap">
        <div className="panel-title">
          <h2>Findings</h2>
          {result ? <span className="chip muted">{result.findings.length} total</span> : null}
        </div>
        {result && sortedFindings.length ? (
          <div className="findings-list">
            {sortedFindings.map((finding) => (
              <FindingRow key={finding.id} finding={finding} onSelect={() => setSelected(finding)} />
            ))}
          </div>
        ) : result ? (
          <EmptyState title="No findings" description="No deterministic findings were detected. Review still depends on production context." />
        ) : (
          <EmptyState title="No findings yet" description="Load a sample or paste your own config, then run an analysis." />
        )}
      </section>

      <FindingDrawer finding={selected} onClose={() => setSelected(null)} />
    </div>
  )
}

export default function AnalyzePage() {
  return (
    <Suspense fallback={<Spinner label="Loading analyzer…" />}>
      <AnalyzeInner />
    </Suspense>
  )
}

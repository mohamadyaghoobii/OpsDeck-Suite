"use client"

import Link from "next/link"
import { useEffect, useState } from "react"
import { getModules, type ModuleInfo } from "../lib/api"
import { formatDate, gradeTone } from "../lib/format"
import { useStore } from "../lib/store"
import { Icon } from "../components/Icon"
import { CountBars, EmptyState, PageHeader, ScoreRing, SeverityBar, SeverityLegend, StatCard } from "../components/ui"

export default function OverviewPage() {
  const { runs, lastResult, activeProject } = useStore()
  const [modules, setModules] = useState<ModuleInfo[]>([])

  useEffect(() => {
    getModules().then((data) => setModules(data.modules)).catch(() => setModules([]))
  }, [])

  const active = modules.filter((m) => m.status === "active")
  const planned = modules.filter((m) => m.status !== "active")
  const ruleTotal = modules.reduce((sum, m) => sum + m.rule_count, 0)
  const openFindings = lastResult?.findings.length ?? 0

  return (
    <div>
      <section className="hero">
        <div>
          <span className="eyebrow">Unified DevSecOps platform</span>
          <h1>One review surface for every config that ships.</h1>
          <p>
            OpsDeck Suite brings Kubernetes, container builds, CI/CD pipelines, infrastructure-as-code,
            secrets, and dependency reviews into a single workspace — with a unified finding schema,
            risk scoring, remediation guidance, and exportable reports.
          </p>
          <div className="hero-actions">
            <Link href="/analyze" className="solid-btn">
              <Icon name="bolt" className="btn-icon" /> Run analysis
            </Link>
            <Link href="/modules" className="ghost-btn">
              <Icon name="modules" className="btn-icon" /> Browse modules
            </Link>
          </div>
        </div>
        <div className="hero-aside">
          {lastResult ? (
            <ScoreRing score={lastResult.score} grade={lastResult.grade} />
          ) : (
            <ScoreRing score={100} grade="A" />
          )}
          <div className="hero-modules">
            {active.map((m) => <span key={m.id} className="chip muted">{m.name}</span>)}
          </div>
        </div>
      </section>

      <div className="grid cols-4">
        <StatCard label="Active modules" value={active.length} hint={`${planned.length} planned`} />
        <StatCard label="Detection rules" value={ruleTotal} hint="Across active modules" />
        <StatCard
          label="Last score"
          value={lastResult ? `${lastResult.score}` : "—"}
          hint={lastResult ? `Grade ${lastResult.grade} · ${lastResult.module_name}` : "No runs yet"}
          tone={lastResult ? gradeTone(lastResult.grade) : undefined}
        />
        <StatCard label="Open findings" value={openFindings} hint={`Workspace: ${activeProject?.name ?? "—"}`} />
      </div>

      <div className="grid cols-2 section-gap">
        <section className="panel">
          <div className="panel-title">
            <h2>Risk breakdown</h2>
            <span className="eyebrow">Last run</span>
          </div>
          {lastResult ? (
            <>
              <div className="result-summary" style={{ marginBottom: 16 }}>
                <ScoreRing score={lastResult.score} grade={lastResult.grade} />
                <p>{lastResult.grade_explanation}</p>
              </div>
              <SeverityBar counts={lastResult.severity_counts} />
              <SeverityLegend counts={lastResult.severity_counts} />
            </>
          ) : (
            <EmptyState
              title="No analysis yet"
              description="Run your first review to see severity and category breakdowns here."
              action={<Link href="/analyze" className="solid-btn small">Go to Analyze</Link>}
            />
          )}
        </section>

        <section className="panel">
          <div className="panel-title">
            <h2>Recent runs</h2>
            <Link href="/findings" className="hint-text">View findings →</Link>
          </div>
          {runs.length ? (
            <div className="run-list">
              {runs.slice(0, 6).map((run) => (
                <div key={run.id} className="run-item">
                  <div>
                    <strong>{run.module_name}</strong>
                    <div className="hint-text">{run.findings_count} findings · {formatDate(run.created_at)}</div>
                  </div>
                  <span className={`run-grade ${gradeTone(run.grade)}`} style={{ color: "var(--text)" }}>{run.grade}</span>
                </div>
              ))}
            </div>
          ) : (
            <EmptyState title="No runs recorded" description="Completed analyses appear here as a lightweight local history." />
          )}
        </section>
      </div>

      {lastResult && lastResult.findings.length ? (
        <div className="grid cols-2 section-gap">
          <section className="panel">
            <div className="panel-title"><h2>Risk by category</h2><span className="eyebrow">last run</span></div>
            <CountBars counts={lastResult.category_counts} accent="var(--accent)" />
          </section>
          <section className="panel">
            <div className="panel-title"><h2>Risk by module</h2><span className="eyebrow">last run</span></div>
            <CountBars counts={lastResult.module_counts} accent="var(--brand-2)" />
          </section>
        </div>
      ) : null}

      <section className="panel section-gap">
        <div className="panel-title">
          <h2>Module status</h2>
          <Link href="/modules" className="hint-text">Full catalog →</Link>
        </div>
        <div className="grid cols-4">
          {modules.map((m) => (
            <div key={m.id} className="stat-card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span className="module-icon" style={{ width: 32, height: 32 }}><Icon name={m.icon} /></span>
                <span className={`status-pill status-${m.status}`}>{m.status}</span>
              </div>
              <strong style={{ fontSize: 15 }}>{m.name}</strong>
              <small className="stat-hint">{m.short_description}</small>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}

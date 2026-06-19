import type { Severity } from "../lib/api"
import { SEVERITY_ORDER, scoreTone } from "../lib/format"

export function PageHeader({ eyebrow, title, description, actions }: {
  eyebrow?: string
  title: string
  description?: string
  actions?: React.ReactNode
}) {
  return (
    <div className="page-header">
      <div>
        {eyebrow ? <span className="eyebrow">{eyebrow}</span> : null}
        <h1>{title}</h1>
        {description ? <p>{description}</p> : null}
      </div>
      {actions ? <div className="page-actions">{actions}</div> : null}
    </div>
  )
}

export function StatCard({ label, value, hint, tone }: {
  label: string
  value: string | number
  hint?: string
  tone?: string
}) {
  return (
    <div className={`stat-card${tone ? ` ${tone}` : ""}`}>
      <span className="stat-label">{label}</span>
      <strong className="stat-value">{value}</strong>
      {hint ? <small className="stat-hint">{hint}</small> : null}
    </div>
  )
}

export function ScoreRing({ score, grade }: { score: number; grade: string }) {
  const radius = 52
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (Math.max(0, Math.min(100, score)) / 100) * circumference
  return (
    <div className={`score-ring ${scoreTone(score)}`}>
      <svg viewBox="0 0 120 120" width="120" height="120">
        <circle cx="60" cy="60" r={radius} className="ring-track" />
        <circle
          cx="60"
          cy="60"
          r={radius}
          className="ring-value"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          transform="rotate(-90 60 60)"
        />
      </svg>
      <div className="score-ring-label">
        <strong>{score}</strong>
        <span>Grade {grade}</span>
      </div>
    </div>
  )
}

export function SeverityBadge({ severity }: { severity: Severity }) {
  return <span className={`badge sev-${severity}`}>{severity}</span>
}

export function SeverityBar({ counts }: { counts: Record<string, number> }) {
  const total = SEVERITY_ORDER.reduce((sum, key) => sum + (counts[key] || 0), 0)
  if (!total) {
    return <div className="severity-bar empty"><span className="seg sev-pass" style={{ width: "100%" }} /></div>
  }
  return (
    <div className="severity-bar">
      {SEVERITY_ORDER.map((key) => {
        const value = counts[key] || 0
        if (!value) return null
        return <span key={key} className={`seg sev-${key}`} style={{ width: `${(value / total) * 100}%` }} title={`${key}: ${value}`} />
      })}
    </div>
  )
}

export function SeverityLegend({ counts }: { counts: Record<string, number> }) {
  return (
    <div className="severity-legend">
      {SEVERITY_ORDER.map((key) => (
        <span key={key} className="legend-item">
          <i className={`legend-dot sev-${key}`} />
          {key} <strong>{counts[key] || 0}</strong>
        </span>
      ))}
    </div>
  )
}

export function CountBars({ counts, accent }: { counts: Record<string, number>; accent?: string }) {
  const entries = Object.entries(counts).sort((a, b) => b[1] - a[1])
  if (!entries.length) {
    return <p className="hint-text">No data to break down yet.</p>
  }
  const max = Math.max(...entries.map(([, value]) => value))
  return (
    <div className="count-bars">
      {entries.map(([label, value]) => (
        <div key={label} className="count-row">
          <span className="count-label">{label}</span>
          <span className="count-track">
            <span className="count-fill" style={{ width: `${(value / max) * 100}%`, background: accent || "var(--brand)" }} />
          </span>
          <strong className="count-value">{value}</strong>
        </div>
      ))}
    </div>
  )
}

export function EmptyState({ title, description, action }: {
  title: string
  description: string
  action?: React.ReactNode
}) {
  return (
    <div className="empty-state">
      <strong>{title}</strong>
      <p>{description}</p>
      {action}
    </div>
  )
}

export function Spinner({ label }: { label?: string }) {
  return (
    <div className="spinner-wrap">
      <span className="spinner" />
      {label ? <span>{label}</span> : null}
    </div>
  )
}

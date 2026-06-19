"use client"

import { useEffect, useState } from "react"
import { apiBase } from "../../lib/api"
import { useStore } from "../../lib/store"
import { PageHeader } from "../../components/ui"

type ReadyState = { environment?: string; ai_provider?: string; status?: string }

const PENALTIES = [
  { severity: "Critical", penalty: 25 },
  { severity: "High", penalty: 15 },
  { severity: "Medium", penalty: 8 },
  { severity: "Low", penalty: 3 },
  { severity: "Info", penalty: 0 },
]

const GRADES = [
  { range: "90–100", grade: "A" },
  { range: "80–89", grade: "B" },
  { range: "70–79", grade: "C" },
  { range: "60–69", grade: "D" },
  { range: "Below 60", grade: "F" },
]

export default function SettingsPage() {
  const { runs, projects } = useStore()
  const [ready, setReady] = useState<ReadyState | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    fetch(`${apiBase}/ready`).then((r) => r.json()).then(setReady).catch(() => setError(true))
  }, [])

  function resetLocal() {
    if (typeof window === "undefined") return
    window.localStorage.removeItem("opsdeck-suite-store-v1")
    window.location.reload()
  }

  return (
    <div>
      <PageHeader
        eyebrow="Settings"
        title="Platform settings"
        description="Runtime configuration and the scoring model that powers every review. AI features are optional and disabled by default."
      />

      <div className="grid cols-2">
        <section className="panel">
          <div className="panel-title"><h2>Runtime</h2></div>
          <table className="data-table">
            <tbody>
              <tr><td>API base URL</td><td><strong>{apiBase}</strong></td></tr>
              <tr><td>API status</td><td>{error ? <span className="badge sev-high">unreachable</span> : <strong>{ready?.status ?? "…"}</strong>}</td></tr>
              <tr><td>Environment</td><td><strong>{ready?.environment ?? "—"}</strong></td></tr>
              <tr><td>AI provider</td><td><span className="chip muted">{ready?.ai_provider ?? "none"}</span></td></tr>
            </tbody>
          </table>
          <p className="hint-text" style={{ marginTop: 12 }}>
            AI is off unless <code>AI_PROVIDER</code> is set on the backend. Even when enabled, Tracepack evidence is
            redacted before any provider call.
          </p>
        </section>

        <section className="panel">
          <div className="panel-title"><h2>Local data</h2></div>
          <table className="data-table">
            <tbody>
              <tr><td>Projects</td><td><strong>{projects.length}</strong></td></tr>
              <tr><td>Stored runs</td><td><strong>{runs.length}</strong></td></tr>
              <tr><td>Persistence</td><td><strong>browser localStorage</strong></td></tr>
            </tbody>
          </table>
          <p className="hint-text" style={{ marginTop: 12 }}>
            Projects and run history live in this browser only. Clearing them does not affect the backend.
          </p>
          <button className="ghost-btn" style={{ marginTop: 12 }} onClick={resetLocal}>Reset local workspace</button>
        </section>

        <section className="panel">
          <div className="panel-title"><h2>Scoring model</h2></div>
          <p className="muted-text" style={{ marginBottom: 12 }}>Scores start at 100 and subtract a severity penalty weighted by finding confidence.</p>
          <table className="data-table">
            <thead><tr><th>Severity</th><th>Base penalty</th></tr></thead>
            <tbody>
              {PENALTIES.map((row) => <tr key={row.severity}><td>{row.severity}</td><td><strong>{row.penalty}</strong></td></tr>)}
            </tbody>
          </table>
        </section>

        <section className="panel">
          <div className="panel-title"><h2>Grade bands</h2></div>
          <table className="data-table">
            <thead><tr><th>Score</th><th>Grade</th></tr></thead>
            <tbody>
              {GRADES.map((row) => <tr key={row.grade}><td>{row.range}</td><td><strong>{row.grade}</strong></td></tr>)}
            </tbody>
          </table>
        </section>
      </div>
    </div>
  )
}

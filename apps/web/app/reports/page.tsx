"use client"

import Link from "next/link"
import { useState } from "react"
import { exportMarkdown, summarizeWithAi } from "../../lib/api"
import { useStore } from "../../lib/store"
import { Icon } from "../../components/Icon"
import { EmptyState, PageHeader, ScoreRing } from "../../components/ui"

export default function ReportsPage() {
  const { lastResult } = useStore()
  const [report, setReport] = useState<string | null>(null)
  const [aiSummary, setAiSummary] = useState<{ output: string; enabled: boolean; provider: string } | null>(null)
  const [busy, setBusy] = useState(false)
  const [copied, setCopied] = useState(false)

  if (!lastResult) {
    return (
      <div>
        <PageHeader eyebrow="Reporting" title="Reports" description="Generate executive and technical reports from a run." />
        <EmptyState
          title="No run to report on"
          description="Run an analysis first, then generate a Markdown report you can copy, download, or hand to stakeholders."
          action={<Link href="/analyze" className="solid-btn small">Go to Analyze</Link>}
        />
      </div>
    )
  }

  async function generate() {
    if (!lastResult) return
    setBusy(true)
    try {
      const data = await exportMarkdown(lastResult)
      setReport(data.report)
    } finally {
      setBusy(false)
    }
  }

  async function generateAi() {
    if (!lastResult) return
    const data = await summarizeWithAi(lastResult)
    setAiSummary(data)
  }

  async function copyReport() {
    if (!report) return
    await navigator.clipboard.writeText(report)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  function download() {
    if (!report) return
    const blob = new Blob([report], { type: "text/markdown" })
    const url = URL.createObjectURL(blob)
    const link = document.createElement("a")
    link.href = url
    link.download = `opsdeck-${lastResult?.project_name ?? "report"}-${lastResult?.run_id}.md`
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div>
      <PageHeader
        eyebrow="Reporting"
        title="Reports"
        description={`Report for ${lastResult.project_name} · ${lastResult.module_name} · ${lastResult.environment}`}
        actions={
          <>
            <button className="ghost-btn" onClick={generateAi}><Icon name="bolt" className="btn-icon" /> AI summary</button>
            <button className="solid-btn" onClick={generate} disabled={busy}>
              <Icon name="reports" className="btn-icon" /> {busy ? "Generating…" : "Generate Markdown"}
            </button>
          </>
        }
      />

      <div className="grid cols-3" style={{ marginBottom: 18 }}>
        <section className="panel" style={{ display: "flex", gap: 18, alignItems: "center" }}>
          <ScoreRing score={lastResult.score} grade={lastResult.grade} />
          <div>
            <strong style={{ fontSize: 18 }}>{lastResult.score}/100</strong>
            <p className="hint-text">{lastResult.report_summary}</p>
          </div>
        </section>
        <section className="panel span-2">
          <span className="eyebrow">Executive summary</span>
          <p className="muted-text" style={{ marginTop: 8 }}>{lastResult.grade_explanation}</p>
          {aiSummary ? (
            <div className="callout section-gap">
              <strong>{aiSummary.enabled ? `AI (${aiSummary.provider})` : "Deterministic summary (AI disabled)"}:</strong>
              <p style={{ marginTop: 6 }}>{aiSummary.output}</p>
            </div>
          ) : null}
        </section>
      </div>

      <section className="panel">
        <div className="panel-title">
          <h2>Markdown report</h2>
          {report ? (
            <div style={{ display: "flex", gap: 8 }}>
              <button className="ghost-btn small" onClick={copyReport}>
                <Icon name={copied ? "check" : "copy"} className="btn-icon" /> {copied ? "Copied" : "Copy"}
              </button>
              <button className="ghost-btn small" onClick={download}>
                <Icon name="download" className="btn-icon" /> Download
              </button>
            </div>
          ) : null}
        </div>
        {report ? (
          <div className="report-preview">{report}</div>
        ) : (
          <EmptyState title="No report generated yet" description="Click Generate Markdown to render a full executive and technical report from this run." />
        )}
      </section>
    </div>
  )
}

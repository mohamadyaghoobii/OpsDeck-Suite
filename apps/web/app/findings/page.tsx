"use client"

import Link from "next/link"
import { useMemo, useState } from "react"
import type { Finding } from "../../lib/api"
import { SEVERITY_RANK } from "../../lib/format"
import { useStore } from "../../lib/store"
import { FindingDrawer } from "../../components/FindingDrawer"
import { FindingRow } from "../../components/FindingRow"
import { EmptyState, PageHeader, SeverityBar, SeverityLegend } from "../../components/ui"

export default function FindingsPage() {
  const { lastResult } = useStore()
  const [search, setSearch] = useState("")
  const [severity, setSeverity] = useState("all")
  const [category, setCategory] = useState("all")
  const [moduleFilter, setModuleFilter] = useState("all")
  const [sort, setSort] = useState("severity")
  const [selected, setSelected] = useState<Finding | null>(null)

  const findings = lastResult?.findings ?? []

  const categories = useMemo(() => Array.from(new Set(findings.map((f) => f.category))).sort(), [findings])
  const modules = useMemo(() => Array.from(new Set(findings.map((f) => f.module_name))).sort(), [findings])

  const filtered = useMemo(() => {
    let list = findings.filter((f) => {
      if (severity !== "all" && f.severity !== severity) return false
      if (category !== "all" && f.category !== category) return false
      if (moduleFilter !== "all" && f.module_name !== moduleFilter) return false
      if (search) {
        const blob = `${f.title} ${f.description} ${f.resource_name ?? ""} ${f.tags.join(" ")}`.toLowerCase()
        if (!blob.includes(search.toLowerCase())) return false
      }
      return true
    })
    if (sort === "severity") {
      list = [...list].sort((a, b) => SEVERITY_RANK[a.severity] - SEVERITY_RANK[b.severity])
    } else {
      list = [...list].sort((a, b) => b.confidence - a.confidence)
    }
    return list
  }, [findings, severity, category, moduleFilter, search, sort])

  if (!lastResult) {
    return (
      <div>
        <PageHeader eyebrow="Queue" title="Findings" description="The unified findings queue from your most recent analysis." />
        <EmptyState
          title="No findings to show"
          description="Run an analysis first. The latest run populates this prioritized, filterable queue."
          action={<Link href="/analyze" className="solid-btn small">Go to Analyze</Link>}
        />
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        eyebrow="Queue"
        title="Findings"
        description={`Latest run: ${lastResult.module_name} · ${lastResult.project_name} · grade ${lastResult.grade}`}
        actions={<Link href="/reports" className="ghost-btn">Export report</Link>}
      />

      <section className="panel" style={{ marginBottom: 18 }}>
        <SeverityBar counts={lastResult.severity_counts} />
        <SeverityLegend counts={lastResult.severity_counts} />
      </section>

      <div className="filters">
        <input className="search" placeholder="Search findings…" value={search} onChange={(e) => setSearch(e.target.value)} />
        <select value={severity} onChange={(e) => setSeverity(e.target.value)}>
          <option value="all">All severities</option>
          {["critical", "high", "medium", "low", "info"].map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="all">All categories</option>
          {categories.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select value={moduleFilter} onChange={(e) => setModuleFilter(e.target.value)}>
          <option value="all">All modules</option>
          {modules.map((m) => <option key={m} value={m}>{m}</option>)}
        </select>
        <select value={sort} onChange={(e) => setSort(e.target.value)}>
          <option value="severity">Sort: severity</option>
          <option value="confidence">Sort: confidence</option>
        </select>
        <span className="hint-text" style={{ marginLeft: "auto" }}>{filtered.length} of {findings.length}</span>
      </div>

      {filtered.length ? (
        <div className="findings-list">
          {filtered.map((finding) => (
            <FindingRow key={finding.id} finding={finding} onSelect={() => setSelected(finding)} />
          ))}
        </div>
      ) : (
        <EmptyState title="No matches" description="No findings match the current filters. Try clearing the search or filters." />
      )}

      <FindingDrawer finding={selected} onClose={() => setSelected(null)} />
    </div>
  )
}

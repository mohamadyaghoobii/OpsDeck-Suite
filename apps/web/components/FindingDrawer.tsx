"use client"

import { useState } from "react"
import type { Finding } from "../lib/api"
import { Icon } from "./Icon"
import { SeverityBadge } from "./ui"

export function FindingDrawer({ finding, onClose }: { finding: Finding | null; onClose: () => void }) {
  const [copied, setCopied] = useState(false)

  if (!finding) return null

  async function copyRemediation() {
    if (!finding) return
    try {
      await navigator.clipboard.writeText(finding.remediation)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      /* clipboard unavailable */
    }
  }

  const location = finding.file_path
    ? `${finding.file_path}${finding.line ? `:${finding.line}` : ""}`
    : "n/a"

  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <aside className="drawer" onClick={(event) => event.stopPropagation()}>
        <div className="drawer-head">
          <div className="drawer-badges">
            <SeverityBadge severity={finding.severity} />
            <span className="chip">{finding.priority}</span>
            <span className="chip muted">{finding.status}</span>
          </div>
          <button className="icon-btn" onClick={onClose} aria-label="Close">×</button>
        </div>
        <h2 className="drawer-title">{finding.title}</h2>
        <div className="drawer-tags">
          <span className="chip">{finding.module_name}</span>
          <span className="chip">{finding.category}</span>
          {finding.tags.map((tag) => <span key={tag} className="chip muted">{tag}</span>)}
        </div>

        <dl className="drawer-meta">
          <div><dt>Rule</dt><dd>{finding.rule_id}</dd></div>
          <div><dt>Resource</dt><dd>{finding.resource_name || "n/a"}</dd></div>
          <div><dt>Location</dt><dd>{location}</dd></div>
          <div><dt>Affected field</dt><dd>{finding.field_path || "n/a"}</dd></div>
          <div><dt>Confidence</dt><dd>{Math.round(finding.confidence * 100)}%</dd></div>
        </dl>

        <section className="drawer-section">
          <h3>Description</h3>
          <p>{finding.description}</p>
        </section>
        <section className="drawer-section">
          <h3>Impact</h3>
          <p>{finding.impact}</p>
        </section>
        <section className="drawer-section">
          <div className="drawer-section-head">
            <h3>Remediation</h3>
            <button className="ghost-btn small" onClick={copyRemediation}>
              <Icon name={copied ? "check" : "copy"} className="btn-icon" />
              {copied ? "Copied" : "Copy"}
            </button>
          </div>
          <p>{finding.remediation}</p>
        </section>
        {finding.evidence ? (
          <section className="drawer-section">
            <h3>Evidence (redacted)</h3>
            <pre>{finding.evidence}</pre>
          </section>
        ) : null}
        {finding.safer_example ? (
          <section className="drawer-section">
            <h3>Safer example</h3>
            <pre className="safe">{finding.safer_example}</pre>
          </section>
        ) : null}
        {finding.references.length ? (
          <section className="drawer-section">
            <h3>References</h3>
            <ul>{finding.references.map((ref) => <li key={ref}>{ref}</li>)}</ul>
          </section>
        ) : null}
      </aside>
    </div>
  )
}

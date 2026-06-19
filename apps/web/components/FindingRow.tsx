import type { Finding } from "../lib/api"
import { SeverityBadge } from "./ui"

export function FindingRow({ finding, onSelect }: { finding: Finding; onSelect: () => void }) {
  const location = finding.file_path
    ? `${finding.file_path}${finding.line ? `:${finding.line}` : ""}`
    : finding.resource_name || finding.module_name

  return (
    <button className={`finding-row sev-border-${finding.severity}`} onClick={onSelect}>
      <div className="finding-row-main">
        <div className="finding-row-top">
          <SeverityBadge severity={finding.severity} />
          <span className="chip">{finding.category}</span>
          <span className="chip muted">{finding.priority}</span>
        </div>
        <strong className="finding-row-title">{finding.title}</strong>
        <p className="finding-row-desc">{finding.description}</p>
      </div>
      <div className="finding-row-meta">
        <span className="finding-module">{finding.module_name}</span>
        <span className="finding-location">{location}</span>
        <span className="finding-confidence">conf {Math.round(finding.confidence * 100)}%</span>
      </div>
    </button>
  )
}

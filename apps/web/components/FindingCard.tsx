import type { Finding } from "../lib/api"

export function FindingCard({ finding }: { finding: Finding }) {
  return (
    <article className={`finding-card severity-${finding.severity}`}>
      <div className="finding-head">
        <div>
          <span className="pill">{finding.severity}</span>
          <span className="pill muted">{finding.category}</span>
        </div>
        <small>{finding.location || finding.resource || finding.module}</small>
      </div>
      <h3>{finding.title}</h3>
      <p>{finding.description}</p>
      <div className="finding-grid">
        <section>
          <strong>Impact</strong>
          <p>{finding.impact}</p>
        </section>
        <section>
          <strong>Remediation</strong>
          <p>{finding.remediation}</p>
        </section>
      </div>
      {finding.evidence ? <pre>{finding.evidence}</pre> : null}
    </article>
  )
}

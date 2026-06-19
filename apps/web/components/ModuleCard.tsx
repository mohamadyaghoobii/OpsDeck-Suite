"use client"

import Link from "next/link"
import type { ModuleInfo } from "../lib/api"
import { Icon } from "./Icon"

export function ModuleCard({ module }: { module: ModuleInfo }) {
  const planned = module.status === "planned"
  return (
    <article className={`module-card${planned ? " planned" : ""}`}>
      <div className="module-card-head">
        <span className="module-icon">
          <Icon name={module.icon} />
        </span>
        <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
          <span className={`status-pill status-${module.status}`}>{module.status}</span>
        </div>
      </div>
      <h3>{module.name}</h3>
      <span className="module-domain">{module.domain}</span>
      <p className="module-desc">{module.long_description}</p>

      {module.input_types.length ? (
        <div className="module-inputs">
          {module.input_types.map((type) => <span key={type} className="chip muted">{type}</span>)}
        </div>
      ) : null}

      {module.rule_categories.length ? (
        <div className="module-inputs">
          {module.rule_categories.slice(0, 4).map((cat) => <span key={cat} className="chip">{cat}</span>)}
        </div>
      ) : null}

      <div className="module-stats">
        <span><strong>{module.rule_count}</strong> rules</span>
        <span><strong>{module.example_count}</strong> examples</span>
        <span className="mode">{module.integration_mode}</span>
      </div>

      {module.source_repository ? (
        <a className="module-repo" href={module.source_repository} target="_blank" rel="noreferrer">
          <Icon name="external" className="btn-icon" /> Source repository
        </a>
      ) : null}

      {module.analyzable && module.status !== "planned" ? (
        <Link href={`/analyze?module=${module.id}`} className="solid-btn full">
          <Icon name="bolt" className="btn-icon" />
          Analyze with {module.name}
        </Link>
      ) : module.id === "opsdeck-core" ? (
        <Link href="/" className="ghost-btn full"><Icon name="overview" className="btn-icon" /> Open control room</Link>
      ) : module.id === "reportbuilder" ? (
        <Link href="/reports" className="ghost-btn full"><Icon name="reports" className="btn-icon" /> Open reports</Link>
      ) : (
        <button className="ghost-btn full" disabled>Planned module</button>
      )}
    </article>
  )
}

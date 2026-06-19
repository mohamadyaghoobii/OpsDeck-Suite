"use client"

import Link from "next/link"
import type { ModuleInfo } from "../lib/api"
import { Icon } from "./Icon"

export function ModuleCard({ module }: { module: ModuleInfo }) {
  const planned = module.status !== "active"
  return (
    <article className={`module-card${planned ? " planned" : ""}`}>
      <div className="module-card-head">
        <span className="module-icon">
          <Icon name={module.icon} />
        </span>
        <span className={`status-pill status-${module.status}`}>{module.status}</span>
      </div>
      <h3>{module.name}</h3>
      <span className="module-domain">{module.domain}</span>
      <p className="module-desc">{module.long_description}</p>
      <div className="module-inputs">
        {module.input_types.map((type) => <span key={type} className="chip muted">{type}</span>)}
      </div>
      <div className="module-stats">
        <span><strong>{module.rule_count}</strong> rules</span>
        <span><strong>{module.example_count}</strong> examples</span>
        <span className="mode">{module.integration_mode}</span>
      </div>
      {module.status === "active" ? (
        <Link href={`/analyze?module=${module.id}`} className="solid-btn full">
          <Icon name="bolt" className="btn-icon" />
          Analyze with {module.name}
        </Link>
      ) : (
        <button className="ghost-btn full" disabled>Planned module</button>
      )}
    </article>
  )
}

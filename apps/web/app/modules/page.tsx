"use client"

import { useEffect, useState } from "react"
import { getModules, type ModuleInfo } from "../../lib/api"
import { ModuleCard } from "../../components/ModuleCard"
import { PageHeader, Spinner } from "../../components/ui"

export default function ModulesPage() {
  const [modules, setModules] = useState<ModuleInfo[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getModules()
      .then((data) => setModules(data.modules))
      .catch(() => setError("Could not load the module registry from the API."))
  }, [])

  const active = modules?.filter((m) => m.status === "active") ?? []
  const experimental = modules?.filter((m) => m.status === "experimental") ?? []
  const planned = modules?.filter((m) => m.status === "planned") ?? []

  return (
    <div>
      <PageHeader
        eyebrow="Catalog"
        title="Review modules"
        description="Each module reviews a specific engineering domain through the same unified finding schema, scoring, and report flow. Standalone module concepts are preserved but presented as one workflow."
      />
      {error ? <div className="error-box">{error}</div> : null}
      {!modules && !error ? <Spinner label="Loading modules…" /> : null}

      {active.length ? (
        <>
          <span className="eyebrow">Active</span>
          <div className="modules-grid section-gap" style={{ marginTop: 10 }}>
            {active.map((m) => <ModuleCard key={m.id} module={m} />)}
          </div>
        </>
      ) : null}

      {experimental.length ? (
        <div className="section-gap">
          <span className="eyebrow">Experimental · embedded</span>
          <div className="modules-grid section-gap" style={{ marginTop: 10 }}>
            {experimental.map((m) => <ModuleCard key={m.id} module={m} />)}
          </div>
        </div>
      ) : null}

      {planned.length ? (
        <div className="section-gap">
          <span className="eyebrow">Planned</span>
          <div className="modules-grid section-gap" style={{ marginTop: 10 }}>
            {planned.map((m) => <ModuleCard key={m.id} module={m} />)}
          </div>
        </div>
      ) : null}
    </div>
  )
}

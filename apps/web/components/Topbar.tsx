"use client"

import Link from "next/link"
import { useStore } from "../lib/store"
import { Icon } from "./Icon"

export function Topbar() {
  const { projects, activeProjectId, setActiveProjectId, activeProject } = useStore()

  return (
    <header className="topbar">
      <div className="topbar-left">
        <label className="project-select">
          <span>Workspace</span>
          <select value={activeProjectId} onChange={(event) => setActiveProjectId(event.target.value)}>
            {projects.map((project) => (
              <option key={project.id} value={project.id}>
                {project.name}
              </option>
            ))}
          </select>
        </label>
        {activeProject ? (
          <span className="env-chip">{activeProject.environment}</span>
        ) : null}
      </div>
      <div className="topbar-right">
        <Link href="/projects" className="ghost-btn">
          <Icon name="plus" className="btn-icon" />
          New project
        </Link>
        <Link href="/analyze" className="solid-btn">
          <Icon name="bolt" className="btn-icon" />
          Run analysis
        </Link>
      </div>
    </header>
  )
}

"use client"

import { useState } from "react"
import { formatDate, gradeTone } from "../../lib/format"
import { useStore } from "../../lib/store"
import { Icon } from "../../components/Icon"
import { PageHeader } from "../../components/ui"

export default function ProjectsPage() {
  const { projects, runs, activeProjectId, setActiveProjectId, createProject, deleteProject } = useStore()
  const [name, setName] = useState("")
  const [environment, setEnvironment] = useState("staging")
  const [team, setTeam] = useState("")
  const [tags, setTags] = useState("")

  function submit(event: React.FormEvent) {
    event.preventDefault()
    if (!name.trim()) return
    createProject({
      name: name.trim(),
      environment,
      team: team.trim() || "Unassigned",
      tags: tags.split(",").map((t) => t.trim()).filter(Boolean),
    })
    setName("")
    setTeam("")
    setTags("")
  }

  function lastRunFor(projectId: string) {
    return runs.find((run) => run.project_id === projectId) ?? null
  }

  return (
    <div>
      <PageHeader
        eyebrow="Workspace"
        title="Projects"
        description="A lightweight local project model. Projects, the active workspace, and run history are stored in your browser — ready to move to a database, auth, and teams later."
      />

      <div className="grid cols-3">
        <section className="panel">
          <div className="panel-title"><h2>New project</h2><Icon name="plus" className="btn-icon" /></div>
          <form onSubmit={submit} style={{ display: "grid", gap: 12 }}>
            <div className="field">
              <label>Name</label>
              <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Payments Platform" />
            </div>
            <div className="field">
              <label>Environment</label>
              <select value={environment} onChange={(e) => setEnvironment(e.target.value)}>
                <option value="production">production</option>
                <option value="staging">staging</option>
                <option value="development">development</option>
                <option value="review">review</option>
              </select>
            </div>
            <div className="field">
              <label>Team</label>
              <input value={team} onChange={(e) => setTeam(e.target.value)} placeholder="Platform Security" />
            </div>
            <div className="field">
              <label>Tags (comma separated)</label>
              <input value={tags} onChange={(e) => setTags(e.target.value)} placeholder="pci, tier-1" />
            </div>
            <button className="solid-btn full" type="submit"><Icon name="plus" className="btn-icon" /> Create project</button>
          </form>
        </section>

        <section className="panel span-2">
          <div className="panel-title"><h2>All projects</h2><span className="chip muted">{projects.length}</span></div>
          <table className="data-table">
            <thead>
              <tr><th>Project</th><th>Environment</th><th>Team</th><th>Last run</th><th></th></tr>
            </thead>
            <tbody>
              {projects.map((project) => {
                const last = lastRunFor(project.id)
                const isActive = project.id === activeProjectId
                return (
                  <tr key={project.id}>
                    <td>
                      <strong>{project.name}</strong>
                      <div className="tag-list" style={{ marginTop: 6 }}>
                        {project.tags.map((tag) => <span key={tag} className="chip muted">{tag}</span>)}
                      </div>
                    </td>
                    <td style={{ textTransform: "capitalize" }}>{project.environment}</td>
                    <td>{project.team}</td>
                    <td>
                      {last ? (
                        <span>
                          <span className={gradeTone(last.grade)} style={{ fontWeight: 700, color: "var(--text)" }}>{last.grade}</span>
                          {" "}· {last.findings_count} findings
                          <div className="hint-text">{formatDate(last.created_at)}</div>
                        </span>
                      ) : <span className="hint-text">No runs yet</span>}
                    </td>
                    <td style={{ textAlign: "right", whiteSpace: "nowrap" }}>
                      {isActive ? (
                        <span className="chip">active</span>
                      ) : (
                        <button className="ghost-btn small" onClick={() => setActiveProjectId(project.id)}>Select</button>
                      )}
                      {projects.length > 1 ? (
                        <button className="ghost-btn small" style={{ marginLeft: 6 }} onClick={() => deleteProject(project.id)}>Delete</button>
                      ) : null}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </section>
      </div>
    </div>
  )
}

"use client"

import { createContext, useContext, useEffect, useMemo, useState } from "react"
import type { AnalyzeResult } from "./api"

export type Project = {
  id: string
  name: string
  environment: string
  team: string
  tags: string[]
  created_at: string
}

export type RunRecord = {
  id: string
  project_id: string
  module: string
  module_name: string
  score: number
  grade: string
  findings_count: number
  created_at: string
  result: AnalyzeResult
}

type StoreState = {
  ready: boolean
  projects: Project[]
  activeProjectId: string
  runs: RunRecord[]
  lastResult: AnalyzeResult | null
  activeProject: Project | null
  setActiveProjectId: (id: string) => void
  createProject: (input: { name: string; environment: string; team: string; tags: string[] }) => Project
  deleteProject: (id: string) => void
  recordRun: (result: AnalyzeResult) => void
  setLastResult: (result: AnalyzeResult | null) => void
}

const STORAGE_KEY = "opsdeck-suite-store-v1"

const seedProject: Project = {
  id: "demo-payments",
  name: "Payments Platform",
  environment: "production",
  team: "Platform Security",
  tags: ["pci", "tier-1"],
  created_at: new Date().toISOString(),
}

const StoreContext = createContext<StoreState | null>(null)

function uid(): string {
  return Math.random().toString(36).slice(2, 10)
}

export function StoreProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false)
  const [projects, setProjects] = useState<Project[]>([seedProject])
  const [activeProjectId, setActiveProjectId] = useState<string>(seedProject.id)
  const [runs, setRuns] = useState<RunRecord[]>([])
  const [lastResult, setLastResult] = useState<AnalyzeResult | null>(null)

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY)
      if (raw) {
        const parsed = JSON.parse(raw)
        if (parsed.projects?.length) setProjects(parsed.projects)
        if (parsed.activeProjectId) setActiveProjectId(parsed.activeProjectId)
        if (parsed.runs) setRuns(parsed.runs)
        if (parsed.lastResult) setLastResult(parsed.lastResult)
      }
    } catch {
      /* ignore corrupt state */
    }
    setReady(true)
  }, [])

  useEffect(() => {
    if (!ready) return
    const payload = JSON.stringify({ projects, activeProjectId, runs: runs.slice(0, 50), lastResult })
    try {
      window.localStorage.setItem(STORAGE_KEY, payload)
    } catch {
      /* ignore quota errors */
    }
  }, [ready, projects, activeProjectId, runs, lastResult])

  const value = useMemo<StoreState>(() => {
    const activeProject = projects.find((p) => p.id === activeProjectId) || projects[0] || null
    return {
      ready,
      projects,
      activeProjectId,
      runs,
      lastResult,
      activeProject,
      setActiveProjectId,
      createProject: (input) => {
        const project: Project = { id: uid(), created_at: new Date().toISOString(), ...input }
        setProjects((prev) => [project, ...prev])
        setActiveProjectId(project.id)
        return project
      },
      deleteProject: (id) => {
        setProjects((prev) => prev.filter((p) => p.id !== id))
        setRuns((prev) => prev.filter((r) => r.project_id !== id))
      },
      recordRun: (result) => {
        const record: RunRecord = {
          id: result.run_id,
          project_id: activeProjectId,
          module: result.module,
          module_name: result.module_name,
          score: result.score,
          grade: result.grade,
          findings_count: result.findings.length,
          created_at: result.created_at,
          result,
        }
        setRuns((prev) => [record, ...prev].slice(0, 50))
        setLastResult(result)
      },
      setLastResult,
    }
  }, [ready, projects, activeProjectId, runs, lastResult])

  return <StoreContext.Provider value={value}>{children}</StoreContext.Provider>
}

export function useStore(): StoreState {
  const ctx = useContext(StoreContext)
  if (!ctx) throw new Error("useStore must be used within StoreProvider")
  return ctx
}

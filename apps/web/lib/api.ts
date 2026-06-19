export type Finding = {
  id: string
  title: string
  module: string
  severity: "critical" | "high" | "medium" | "low" | "info"
  status: string
  category: string
  resource?: string | null
  location?: string | null
  evidence?: string | null
  description: string
  impact: string
  remediation: string
  safer_example?: string | null
  confidence: number
}

export type AnalyzeResult = {
  project_name: string
  module: string
  score: number
  grade: string
  summary: string
  findings: Finding[]
  resources: Array<{ type: string; name: string; risk_hint?: string | null }>
  severity_counts: Record<string, number>
  category_counts: Record<string, number>
  recommended_next_steps: string[]
}

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8080"

export async function analyzeModule(module: string, content: string, filename: string): Promise<AnalyzeResult> {
  const response = await fetch(`${apiBase}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ module, content, filename, project_name: "opsdeck-suite-demo" })
  })
  if (!response.ok) {
    throw new Error(`Analysis failed with status ${response.status}`)
  }
  return response.json()
}

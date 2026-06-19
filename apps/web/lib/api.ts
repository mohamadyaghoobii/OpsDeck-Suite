export type Severity = "critical" | "high" | "medium" | "low" | "info"

export type Finding = {
  id: string
  rule_id: string
  module: string
  module_name: string
  title: string
  severity: Severity
  status: string
  category: string
  priority: string
  resource_type?: string | null
  resource_name?: string | null
  file_path?: string | null
  line?: number | null
  field_path?: string | null
  evidence?: string | null
  description: string
  impact: string
  remediation: string
  safer_example?: string | null
  confidence: number
  references: string[]
  tags: string[]
}

export type TopRisk = {
  rule_id: string
  title: string
  severity: Severity
  module: string
  resource?: string | null
}

export type ResourceSummary = {
  type: string
  name: string
  risk_hint?: string | null
}

export type AnalyzeResult = {
  run_id: string
  project_name: string
  environment: string
  module: string
  module_name: string
  input_type: string
  score: number
  grade: string
  grade_explanation: string
  summary: string
  report_summary: string
  findings: Finding[]
  resources: ResourceSummary[]
  severity_counts: Record<string, number>
  category_counts: Record<string, number>
  module_counts: Record<string, number>
  top_risks: TopRisk[]
  recommended_next_steps: string[]
  created_at: string
}

export type ModuleInfo = {
  id: string
  name: string
  slug: string
  short_description: string
  long_description: string
  status: "active" | "planned" | "experimental"
  domain: string
  category: string
  input_types: string[]
  rule_categories: string[]
  example_files: string[]
  rule_count: number
  example_count: number
  route: string
  endpoint: string
  icon: string
  integration_mode: "embedded" | "api" | "planned"
  analyzable: boolean
  source_repository?: string | null
  roadmap_notes?: string | null
}

export type RuleInfo = {
  id: string
  module: string
  title: string
  severity: Severity
  category: string
  description: string
}

export type ExampleFile = {
  name: string
  content: string
  size: number
  module: string
  input_type: string
  profile: string
}

export type IntegrationSchema = Record<string, unknown>

export const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8080"

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    cache: "no-store",
  })
  if (!response.ok) {
    throw new Error(`Request to ${path} failed with status ${response.status}`)
  }
  return response.json() as Promise<T>
}

export type AnalyzeInput = {
  module: string
  content: string
  filename?: string
  project_name?: string
  environment?: string
  categories?: string[]
}

export function analyze(input: AnalyzeInput): Promise<AnalyzeResult> {
  return request<AnalyzeResult>("/api/analyze", {
    method: "POST",
    body: JSON.stringify(input),
  })
}

export function getModules(): Promise<{ modules: ModuleInfo[]; categories: string[] }> {
  return request("/api/modules")
}

export function getRules(): Promise<{ rules: RuleInfo[] }> {
  return request("/api/rules")
}

export function getExamples(): Promise<{ examples: ExampleFile[] }> {
  return request("/api/examples")
}

export function getIntegrationSchema(): Promise<IntegrationSchema> {
  return request("/api/integration/schema")
}

export function exportMarkdown(result: AnalyzeResult): Promise<{ report: string }> {
  return request("/api/report/markdown", {
    method: "POST",
    body: JSON.stringify({ result }),
  })
}

export async function summarizeWithAi(result: AnalyzeResult): Promise<{ output: string; enabled: boolean; provider: string; notes: string[] }> {
  return request("/api/ai/summarize", {
    method: "POST",
    body: JSON.stringify({ result }),
  })
}

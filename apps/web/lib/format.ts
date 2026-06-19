import type { Severity } from "./api"

export const SEVERITY_ORDER: Severity[] = ["critical", "high", "medium", "low", "info"]

export const SEVERITY_RANK: Record<Severity, number> = {
  critical: 0,
  high: 1,
  medium: 2,
  low: 3,
  info: 4,
}

export function gradeTone(grade: string): string {
  if (grade === "A") return "tone-pass"
  if (grade === "B") return "tone-low"
  if (grade === "C") return "tone-medium"
  if (grade === "D") return "tone-high"
  return "tone-critical"
}

export function scoreTone(score: number): string {
  if (score >= 90) return "tone-pass"
  if (score >= 80) return "tone-low"
  if (score >= 70) return "tone-medium"
  if (score >= 60) return "tone-high"
  return "tone-critical"
}

export function formatDate(iso: string): string {
  try {
    return new Date(iso).toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    })
  } catch {
    return iso
  }
}

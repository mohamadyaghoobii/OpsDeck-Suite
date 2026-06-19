from app.schemas import Finding, TopRisk

PENALTIES = {
    "critical": 25,
    "high": 15,
    "medium": 8,
    "low": 3,
    "info": 0,
}

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def counts_by(items: list[Finding], field: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        value = getattr(item, field)
        counts[value] = counts.get(value, 0) + 1
    return counts


def grade_for(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def calculate_score(findings: list[Finding]) -> tuple[int, str]:
    score = 100
    for finding in findings:
        penalty = PENALTIES.get(finding.severity, 0)
        score -= round(penalty * max(0.3, min(1.0, finding.confidence)))
    score = max(0, min(100, score))
    return score, grade_for(score)


def grade_explanation(score: int, grade: str, severity_counts: dict[str, int]) -> str:
    if not severity_counts:
        return f"Grade {grade} with a clean deterministic pass. No findings reduced the baseline score of 100."
    parts = []
    for severity in ["critical", "high", "medium", "low"]:
        if severity_counts.get(severity):
            parts.append(f"{severity_counts[severity]} {severity}")
    breakdown = ", ".join(parts) if parts else "minor findings"
    return f"Grade {grade} at {score}/100. The score started at 100 and was reduced by {breakdown} findings weighted by confidence."


def top_risks(findings: list[Finding], limit: int = 5) -> list[TopRisk]:
    ranked = sorted(
        findings,
        key=lambda f: (SEVERITY_ORDER.get(f.severity, 5), -f.confidence),
    )
    risks: list[TopRisk] = []
    for finding in ranked[:limit]:
        resource = finding.resource_name or finding.file_path or finding.module_name
        risks.append(TopRisk(
            rule_id=finding.rule_id,
            title=finding.title,
            severity=finding.severity,
            module=finding.module,
            resource=resource,
        ))
    return risks

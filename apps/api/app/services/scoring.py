from app.schemas import Finding

PENALTIES = {
    "critical": 25,
    "high": 15,
    "medium": 8,
    "low": 3,
    "info": 0,
}

def counts_by(items: list[Finding], field: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        value = getattr(item, field)
        counts[value] = counts.get(value, 0) + 1
    return counts

def calculate_score(findings: list[Finding]) -> tuple[int, str]:
    score = 100
    for finding in findings:
        penalty = PENALTIES.get(finding.severity, 0)
        score -= round(penalty * max(0.3, min(1.0, finding.confidence)))
    score = max(0, min(100, score))
    if score >= 90:
        grade = "A"
    elif score >= 75:
        grade = "B"
    elif score >= 60:
        grade = "C"
    elif score >= 40:
        grade = "D"
    else:
        grade = "F"
    return score, grade

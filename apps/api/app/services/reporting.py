from app.schemas import AnalyzeResponse


def markdown_report(result: AnalyzeResponse) -> str:
    lines = [
        f"# OpsDeck Suite Report: {result.project_name}",
        "",
        f"Module: {result.module}",
        f"Score: {result.score}",
        f"Grade: {result.grade}",
        "",
        "## Summary",
        "",
        result.summary,
        "",
        "## Severity Counts",
        "",
    ]
    if result.severity_counts:
        for key, value in result.severity_counts.items():
            lines.append(f"- {key}: {value}")
    else:
        lines.append("- none: 0")
    lines.extend(["", "## Findings", ""])
    if not result.findings:
        lines.append("No deterministic findings were detected.")
    for item in result.findings:
        lines.extend([
            f"### {item.title}",
            "",
            f"Severity: {item.severity}",
            f"Category: {item.category}",
            f"Resource: {item.resource or 'n/a'}",
            f"Location: {item.location or 'n/a'}",
            "",
            item.description,
            "",
            f"Impact: {item.impact}",
            "",
            f"Remediation: {item.remediation}",
            "",
        ])
    lines.extend(["## Recommended Next Steps", ""])
    for step in result.recommended_next_steps:
        lines.append(f"- {step}")
    return "\n".join(lines)

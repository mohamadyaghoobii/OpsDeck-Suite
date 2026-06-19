from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.services.analyzers import analyze_dockyard, analyze_gatehouse, analyze_podscope, analyze_stacklint, analyze_tracepack
from app.services.detection import detect_module
from app.services.scoring import calculate_score, counts_by

ANALYZERS = {
    "podscope": analyze_podscope,
    "dockyard": analyze_dockyard,
    "gatehouse": analyze_gatehouse,
    "stacklint": analyze_stacklint,
    "tracepack": analyze_tracepack,
}

NEXT_STEPS = {
    "podscope": ["Remove privileged workloads", "Pin container images", "Add Kubernetes securityContext defaults"],
    "dockyard": ["Pin base images", "Add a non-root runtime user", "Avoid remote shell installers"],
    "gatehouse": ["Pin third-party actions", "Review secret usage", "Reduce privileged trigger usage"],
    "stacklint": ["Restrict public exposure", "Review storage and database encryption", "Pin modules and providers"],
    "tracepack": ["Rotate exposed credentials", "Pin dependencies", "Generate and store an SBOM"],
}


def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    module = request.module
    if module == "auto":
        module = detect_module(request.content, request.filename)
    analyzer = ANALYZERS.get(module, analyze_tracepack)
    findings, resources = analyzer(request.content)
    score, grade = calculate_score(findings)
    if findings:
        summary = f"{len(findings)} findings were detected by {module}. The current risk grade is {grade}."
    else:
        summary = f"No deterministic findings were detected by {module}. Review still depends on production context."
    return AnalyzeResponse(
        project_name=request.project_name or "local-review",
        module=module,
        score=score,
        grade=grade,
        summary=summary,
        findings=findings,
        resources=resources,
        severity_counts=counts_by(findings, "severity"),
        category_counts=counts_by(findings, "category"),
        recommended_next_steps=NEXT_STEPS.get(module, ["Review findings", "Export report", "Connect the standalone module for deeper scanning"]),
    )

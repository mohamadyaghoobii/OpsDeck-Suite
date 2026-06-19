import uuid
from datetime import datetime, timezone

from app.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    BatchAnalyzeRequest,
    BatchAnalyzeResponse,
    Finding,
)
from app.services.analyzers import (
    analyze_cloudposture,
    analyze_dockyard,
    analyze_gatehouse,
    analyze_podscope,
    analyze_signalbook,
    analyze_stacklint,
    analyze_tracepack,
)
from app.services.detection import detect_input_type, detect_module
from app.services.modules import MODULE_NAMES
from app.services.scoring import (
    calculate_score,
    counts_by,
    grade_explanation,
    top_risks,
)

ANALYZERS = {
    "podscope": analyze_podscope,
    "dockyard": analyze_dockyard,
    "gatehouse": analyze_gatehouse,
    "stacklint": analyze_stacklint,
    "tracepack": analyze_tracepack,
    "signalbook": analyze_signalbook,
    "cloudposture": analyze_cloudposture,
}

NEXT_STEPS = {
    "podscope": [
        "Remove privileged workloads and host namespace usage",
        "Pin container images to immutable digests",
        "Add securityContext and resource limits to every workload",
    ],
    "dockyard": [
        "Pin base images to a version or digest",
        "Add a dedicated non-root runtime user",
        "Remove remote shell installers from the build",
    ],
    "gatehouse": [
        "Pin third-party actions to commit SHAs",
        "Scope workflow token permissions to read-only by default",
        "Remove secret echoing and dangerous triggers",
    ],
    "stacklint": [
        "Restrict public ingress and database exposure",
        "Enable encryption on storage and managed services",
        "Move sensitive resources into private networks",
    ],
    "tracepack": [
        "Rotate any exposed credentials immediately",
        "Pin dependency versions for reproducible builds",
        "Generate and store an SBOM for the project",
    ],
    "signalbook": [
        "Add for durations and severity labels to alerts",
        "Attach runbook links to every alert",
        "Define SLOs and track error budgets",
    ],
    "cloudposture": [
        "Block public storage and restrict open security groups",
        "Enable encryption and audit logging everywhere",
        "Apply least privilege to over-privileged identities",
    ],
}

DEFAULT_NEXT_STEPS = [
    "Review the findings queue and triage by severity",
    "Export a report for the project record",
    "Connect the standalone module for deeper scanning",
]


def _finalize_findings(findings: list[Finding], categories: list[str] | None) -> list[Finding]:
    if categories:
        allowed = {c.lower() for c in categories}
        findings = [f for f in findings if f.category.lower() in allowed]
    for index, finding in enumerate(findings, start=1):
        finding.id = f"{finding.module}-{finding.rule_id}-{index}"
    return findings


def _run_module(module: str, content: str, filename: str | None) -> tuple[list[Finding], list]:
    analyzer = ANALYZERS.get(module, analyze_tracepack)
    return analyzer(content, filename)


def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    module = request.module
    if module == "auto":
        module = detect_module(request.content, request.filename)
    input_type = request.input_type or detect_input_type(request.content, request.filename)
    findings, resources = _run_module(module, request.content, request.filename)
    findings = _finalize_findings(findings, request.categories)

    score, grade = calculate_score(findings)
    severity_counts = counts_by(findings, "severity")
    category_counts = counts_by(findings, "category")
    module_counts = counts_by(findings, "module")

    if findings:
        summary = (
            f"{len(findings)} findings detected by {MODULE_NAMES.get(module, module)}. "
            f"Current risk grade is {grade} ({score}/100)."
        )
    else:
        summary = (
            f"No deterministic findings from {MODULE_NAMES.get(module, module)}. "
            "Review still depends on production context."
        )

    report_summary = (
        f"{request.project_name or 'local-review'} scored {score}/100 (grade {grade}) on the "
        f"{MODULE_NAMES.get(module, module)} review with {len(findings)} findings across "
        f"{len(category_counts)} categories."
    )

    return AnalyzeResponse(
        run_id=uuid.uuid4().hex[:12],
        project_name=request.project_name or "local-review",
        environment=request.environment or "review",
        module=module,
        module_name=MODULE_NAMES.get(module, module),
        input_type=input_type,
        score=score,
        grade=grade,
        grade_explanation=grade_explanation(score, grade, severity_counts),
        summary=summary,
        report_summary=report_summary,
        findings=findings,
        resources=resources,
        severity_counts=severity_counts,
        category_counts=category_counts,
        module_counts=module_counts,
        top_risks=top_risks(findings),
        recommended_next_steps=NEXT_STEPS.get(module, DEFAULT_NEXT_STEPS),
        created_at=datetime.now(timezone.utc).isoformat(),
    )


def analyze_batch(request: BatchAnalyzeRequest) -> BatchAnalyzeResponse:
    results: list[AnalyzeResponse] = []
    all_findings: list[Finding] = []
    modules_used: set[str] = set()

    for item in request.files:
        sub = analyze(AnalyzeRequest(
            module=item.module,
            content=item.content,
            filename=item.file_path or item.filename,
            input_type=item.input_type,
            project_name=request.project_name,
            environment=request.environment,
            strict_mode=request.strict_mode,
        ))
        results.append(sub)
        all_findings.extend(sub.findings)
        modules_used.add(sub.module_name)

    score, grade = calculate_score(all_findings)
    severity_counts = counts_by(all_findings, "severity")
    category_counts = counts_by(all_findings, "category")
    module_counts = counts_by(all_findings, "module")

    next_steps: list[str] = []
    for sub in results:
        for step in sub.recommended_next_steps:
            if step not in next_steps:
                next_steps.append(step)

    summary = (
        f"Merge-risk score {score}/100 (grade {grade}) across {len(request.files)} files and "
        f"{len(modules_used)} modules with {len(all_findings)} total findings."
    )

    return BatchAnalyzeResponse(
        run_id=uuid.uuid4().hex[:12],
        project_name=request.project_name or "local-review",
        environment=request.environment or "review",
        score=score,
        grade=grade,
        grade_explanation=grade_explanation(score, grade, severity_counts),
        summary=summary,
        results=results,
        findings=all_findings,
        severity_counts=severity_counts,
        category_counts=category_counts,
        module_counts=module_counts,
        top_risks=top_risks(all_findings, limit=8),
        recommended_next_steps=next_steps[:8] or DEFAULT_NEXT_STEPS,
        created_at=datetime.now(timezone.utc).isoformat(),
    )

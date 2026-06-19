from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

from app.core.settings import settings
from app.schemas import (
    AIRemediateRequest,
    AISummarizeRequest,
    AnalyzeRequest,
    BatchAnalyzeRequest,
    MarkdownReportRequest,
)
from app.services import ai
from app.services.examples import load_examples
from app.services.modules import CATEGORIES, MODULES, RULES
from app.services.orchestrator import analyze, analyze_batch
from app.services.reporting import html_report, markdown_report

router = APIRouter(prefix="/api")


@router.get("/modules")
def get_modules():
    return {"modules": MODULES, "categories": CATEGORIES}


@router.get("/rules")
def get_rules():
    return {"rules": RULES}


@router.get("/examples")
def get_examples():
    return {"examples": load_examples()}


@router.post("/analyze")
def post_analyze(request: AnalyzeRequest):
    return analyze(request)


@router.post("/analyze/batch")
def post_analyze_batch(request: BatchAnalyzeRequest):
    return analyze_batch(request)


@router.post("/report/markdown")
def post_markdown_report(request: MarkdownReportRequest):
    return {"report": markdown_report(request.result)}


@router.post("/report/html", response_class=PlainTextResponse)
def post_html_report(request: MarkdownReportRequest):
    return html_report(request.result)


@router.post("/ai/summarize")
def post_ai_summarize(request: AISummarizeRequest):
    return ai.summarize(request.result)


@router.post("/ai/remediate")
def post_ai_remediate(request: AIRemediateRequest):
    return ai.remediate(request.finding)


@router.get("/integration/schema")
def integration_schema():
    return {
        "platform": "opsdeck-suite",
        "version": settings.api_version,
        "analyze_request": [
            "module", "content", "filename", "input_type", "project_name",
            "environment", "strict_mode", "categories", "tags",
        ],
        "finding_fields": [
            "id", "rule_id", "module", "module_name", "title", "severity", "status",
            "category", "priority", "resource_type", "resource_name", "file_path",
            "line", "field_path", "evidence", "description", "impact", "remediation",
            "safer_example", "confidence", "references", "tags",
        ],
        "result_fields": [
            "run_id", "project_name", "environment", "module", "module_name", "input_type",
            "score", "grade", "grade_explanation", "summary", "report_summary", "findings",
            "resources", "severity_counts", "category_counts", "module_counts", "top_risks",
            "recommended_next_steps", "created_at",
        ],
        "severity_values": ["critical", "high", "medium", "low", "info"],
        "status_values": ["fail", "warn", "pass", "info"],
        "integration_modes": ["embedded", "api", "planned"],
        "integration_targets": [
            "github-actions", "gitlab-ci", "jenkins", "terraform-cloud", "atlantis",
            "spacelift", "kubernetes-admission", "slack", "jira", "linear", "siem", "webhook",
        ],
        "external_scanners": [
            "checkov", "tfsec", "trivy", "syft", "grype", "semgrep",
            "gitguardian", "gitleaks", "cyclonedx", "spdx", "opa", "conftest",
        ],
        "webhook_example": {
            "event": "run.completed",
            "platform": "opsdeck-suite",
            "run_id": "a1b2c3d4e5f6",
            "project_name": "payments-platform",
            "module": "podscope",
            "score": 62,
            "grade": "D",
            "severity_counts": {"critical": 1, "high": 1, "medium": 2},
            "top_risk": "Privileged container detected",
            "report_url": "/api/report/markdown",
        },
    }

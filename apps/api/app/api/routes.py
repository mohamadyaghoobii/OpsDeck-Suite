from fastapi import APIRouter
from app.schemas import AnalyzeRequest, MarkdownReportRequest
from app.services.examples import load_examples
from app.services.modules import MODULES, RULES
from app.services.orchestrator import analyze
from app.services.reporting import markdown_report

router = APIRouter(prefix="/api")

@router.get("/modules")
def get_modules():
    return {"modules": MODULES}

@router.get("/rules")
def get_rules():
    return {"rules": RULES}

@router.get("/examples")
def get_examples():
    return {"examples": load_examples()}

@router.post("/analyze")
def post_analyze(request: AnalyzeRequest):
    return analyze(request)

@router.post("/report/markdown")
def post_markdown_report(request: MarkdownReportRequest):
    return {"report": markdown_report(request.result)}

@router.get("/integration/schema")
def integration_schema():
    return {
        "platform": "opsdeck-suite",
        "version": "0.1.0",
        "module_request": ["module", "content", "filename", "project_name", "environment", "strict_mode"],
        "finding_fields": ["id", "title", "module", "severity", "status", "category", "resource", "location", "evidence", "description", "impact", "remediation", "safer_example", "confidence"],
        "result_fields": ["project_name", "module", "score", "grade", "summary", "findings", "resources", "severity_counts", "category_counts", "recommended_next_steps"],
    }

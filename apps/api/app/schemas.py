from typing import Literal
from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low", "info"]
Status = Literal["fail", "warn", "pass", "info"]
ModuleName = Literal["auto", "podscope", "dockyard", "gatehouse", "stacklint", "tracepack"]

class ModuleInfo(BaseModel):
    id: str
    name: str
    repository: str | None = None
    status: str
    purpose: str
    input_types: list[str]

class AnalyzeRequest(BaseModel):
    module: ModuleName = "auto"
    content: str = Field(min_length=1)
    filename: str | None = None
    project_name: str | None = None
    environment: str | None = "review"
    strict_mode: bool = False

class Finding(BaseModel):
    id: str
    title: str
    module: str
    severity: Severity
    status: Status
    category: str
    resource: str | None = None
    location: str | None = None
    evidence: str | None = None
    description: str
    impact: str
    remediation: str
    safer_example: str | None = None
    confidence: float = 0.8

class ResourceSummary(BaseModel):
    type: str
    name: str
    risk_hint: str | None = None

class AnalyzeResponse(BaseModel):
    project_name: str
    module: str
    score: int
    grade: str
    summary: str
    findings: list[Finding]
    resources: list[ResourceSummary]
    severity_counts: dict[str, int]
    category_counts: dict[str, int]
    recommended_next_steps: list[str]

class MarkdownReportRequest(BaseModel):
    result: AnalyzeResponse

class RuleInfo(BaseModel):
    id: str
    module: str
    title: str
    severity: Severity
    category: str

from typing import Literal, Optional
from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low", "info"]
Status = Literal["fail", "warn", "pass", "info"]
Priority = Literal["P1", "P2", "P3", "P4"]
ModuleName = Literal[
    "auto", "podscope", "dockyard", "gatehouse", "stacklint",
    "tracepack", "signalbook", "cloudposture",
]
ModuleStatus = Literal["active", "planned", "experimental"]
IntegrationMode = Literal["embedded", "api", "planned"]


class ModuleInfo(BaseModel):
    id: str
    name: str
    slug: str
    short_description: str
    long_description: str
    status: ModuleStatus
    domain: str
    category: str
    input_types: list[str]
    rule_categories: list[str] = []
    example_files: list[str] = []
    rule_count: int = 0
    example_count: int = 0
    route: str
    endpoint: str
    icon: str
    integration_mode: IntegrationMode
    analyzable: bool = True
    source_repository: Optional[str] = None
    roadmap_notes: Optional[str] = None


class RuleInfo(BaseModel):
    id: str
    module: str
    title: str
    severity: Severity
    category: str
    description: str


class AnalyzeRequest(BaseModel):
    module: ModuleName = "auto"
    content: str = Field(min_length=1)
    filename: Optional[str] = None
    input_type: Optional[str] = None
    project_name: Optional[str] = None
    environment: Optional[str] = "review"
    strict_mode: bool = False
    categories: Optional[list[str]] = None
    tags: list[str] = []


class BatchFile(BaseModel):
    filename: str
    content: str = Field(min_length=1)
    file_path: Optional[str] = None
    input_type: Optional[str] = None
    module: ModuleName = "auto"


class BatchAnalyzeRequest(BaseModel):
    project_name: Optional[str] = None
    environment: Optional[str] = "review"
    strict_mode: bool = False
    files: list[BatchFile] = Field(min_length=1)


class Finding(BaseModel):
    id: str
    rule_id: str
    module: str
    module_name: str
    title: str
    severity: Severity
    status: Status
    category: str
    priority: Priority
    resource_type: Optional[str] = None
    resource_name: Optional[str] = None
    file_path: Optional[str] = None
    line: Optional[int] = None
    field_path: Optional[str] = None
    evidence: Optional[str] = None
    description: str
    impact: str
    remediation: str
    safer_example: Optional[str] = None
    confidence: float = 0.8
    references: list[str] = []
    tags: list[str] = []


class ResourceSummary(BaseModel):
    type: str
    name: str
    risk_hint: Optional[str] = None


class TopRisk(BaseModel):
    rule_id: str
    title: str
    severity: Severity
    module: str
    resource: Optional[str] = None


class AnalyzeResponse(BaseModel):
    run_id: str
    project_name: str
    environment: str
    module: str
    module_name: str
    input_type: str
    score: int
    grade: str
    grade_explanation: str
    summary: str
    report_summary: str
    findings: list[Finding]
    resources: list[ResourceSummary]
    severity_counts: dict[str, int]
    category_counts: dict[str, int]
    module_counts: dict[str, int]
    top_risks: list[TopRisk]
    recommended_next_steps: list[str]
    created_at: str


class BatchAnalyzeResponse(BaseModel):
    run_id: str
    project_name: str
    environment: str
    score: int
    grade: str
    grade_explanation: str
    summary: str
    results: list[AnalyzeResponse]
    findings: list[Finding]
    severity_counts: dict[str, int]
    category_counts: dict[str, int]
    module_counts: dict[str, int]
    top_risks: list[TopRisk]
    recommended_next_steps: list[str]
    created_at: str


class MarkdownReportRequest(BaseModel):
    result: AnalyzeResponse


class AISummarizeRequest(BaseModel):
    result: AnalyzeResponse


class AIRemediateRequest(BaseModel):
    finding: Finding


class AIResponse(BaseModel):
    provider: str
    enabled: bool
    mode: str
    output: str
    notes: list[str] = []

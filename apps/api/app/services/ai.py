from app.core.settings import settings
from app.schemas import AIResponse, AnalyzeResponse, Finding
from app.services.redaction import redact_line

SUPPORTED_PROVIDERS = ["none", "openai", "anthropic", "local"]


def _provider() -> str:
    provider = (settings.ai_provider or "none").lower()
    return provider if provider in SUPPORTED_PROVIDERS else "none"


def _redact_finding(finding: Finding) -> Finding:
    safe = finding.model_copy(deep=True)
    if safe.evidence:
        safe.evidence = redact_line(safe.evidence)
    return safe


def _deterministic_summary(result: AnalyzeResponse) -> str:
    severity = ", ".join(f"{count} {name}" for name, count in result.severity_counts.items()) or "no findings"
    lead = result.top_risks[0].title if result.top_risks else "no dominant risk"
    return (
        f"{result.project_name} scored {result.score}/100 (grade {result.grade}) on the {result.module_name} review. "
        f"Severity profile: {severity}. The most urgent item is '{lead}'. "
        "Prioritize critical and high findings, then pin versions and reduce public exposure."
    )


def _deterministic_remediation(finding: Finding) -> str:
    safe = _redact_finding(finding)
    lines = [
        f"Priority {safe.priority} ({safe.severity}): {safe.title}.",
        f"Why it matters: {safe.impact}",
        f"Fix: {safe.remediation}",
    ]
    if safe.safer_example:
        lines.append(f"Safer pattern:\n{safe.safer_example}")
    return "\n".join(lines)


def summarize(result: AnalyzeResponse) -> AIResponse:
    provider = _provider()
    if provider == "none":
        return AIResponse(
            provider="none",
            enabled=False,
            mode="deterministic",
            output=_deterministic_summary(result),
            notes=["AI is disabled. Set AI_PROVIDER to enable a remote provider.", "No data left this service."],
        )
    return AIResponse(
        provider=provider,
        enabled=True,
        mode="provider-stub",
        output=_deterministic_summary(result),
        notes=[
            f"Provider '{provider}' is selected but no client is configured in this build.",
            "Configure provider credentials to enable live generation.",
        ],
    )


def remediate(finding: Finding) -> AIResponse:
    provider = _provider()
    notes = ["Evidence is redacted before any AI provider call."]
    if provider == "none":
        return AIResponse(
            provider="none",
            enabled=False,
            mode="deterministic",
            output=_deterministic_remediation(finding),
            notes=notes + ["AI is disabled. Output is generated locally."],
        )
    return AIResponse(
        provider=provider,
        enabled=True,
        mode="provider-stub",
        output=_deterministic_remediation(finding),
        notes=notes + [f"Provider '{provider}' is selected but no client is configured in this build."],
    )

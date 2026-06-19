import re
from typing import Optional

from app.schemas import Finding, ResourceSummary
from app.services.detection import parse_json, parse_yaml_documents
from app.services.modules import MODULE_NAMES
from app.services.redaction import redact_line

SEVERITY_PRIORITY = {"critical": "P1", "high": "P2", "medium": "P3", "low": "P4", "info": "P4"}


def make_finding(
    rule_id: str,
    title: str,
    module: str,
    severity: str,
    category: str,
    description: str,
    impact: str,
    remediation: str,
    *,
    status: str = "fail",
    resource_type: Optional[str] = None,
    resource_name: Optional[str] = None,
    file_path: Optional[str] = None,
    line: Optional[int] = None,
    field_path: Optional[str] = None,
    evidence: Optional[str] = None,
    safer_example: Optional[str] = None,
    confidence: float = 0.8,
    references: Optional[list[str]] = None,
    tags: Optional[list[str]] = None,
) -> Finding:
    return Finding(
        id=rule_id,
        rule_id=rule_id,
        module=module,
        module_name=MODULE_NAMES.get(module, module.title()),
        title=title,
        severity=severity,
        status=status,
        category=category,
        priority=SEVERITY_PRIORITY[severity],
        resource_type=resource_type,
        resource_name=resource_name,
        file_path=file_path,
        line=line,
        field_path=field_path,
        evidence=redact_line(evidence) if evidence else None,
        description=description,
        impact=impact,
        remediation=remediation,
        safer_example=safer_example,
        confidence=confidence,
        references=references or [],
        tags=tags or [],
    )


def analyze_podscope(content: str, filename: Optional[str] = None) -> tuple[list[Finding], list[ResourceSummary]]:
    docs = parse_yaml_documents(content)
    findings: list[Finding] = []
    resources: list[ResourceSummary] = []
    for index, doc in enumerate(docs):
        kind = str(doc.get("kind", "Unknown"))
        metadata = doc.get("metadata") if isinstance(doc.get("metadata"), dict) else {}
        name = str(metadata.get("name", f"document-{index + 1}"))
        resources.append(ResourceSummary(type=kind, name=name, risk_hint="kubernetes workload"))
        spec = doc.get("spec") if isinstance(doc.get("spec"), dict) else {}
        template = spec.get("template") if isinstance(spec.get("template"), dict) else {}
        pod_spec = template.get("spec") if isinstance(template.get("spec"), dict) else spec
        if pod_spec.get("hostNetwork") is True:
            findings.append(make_finding(
                "k8s-host-network", "Host network is enabled", "podscope", "high", "Network Exposure",
                "The workload uses the host network namespace.",
                "A compromised pod may reach services bound to the node network and bypass network policy.",
                "Disable hostNetwork unless the workload has a clear infrastructure requirement.",
                resource_type=kind, resource_name=name, file_path=filename, field_path="spec.hostNetwork",
                evidence="hostNetwork: true", tags=["kubernetes", "network"]))
        pod_security = pod_spec.get("securityContext") if isinstance(pod_spec.get("securityContext"), dict) else {}
        run_as_non_root = pod_security.get("runAsNonRoot")
        containers = pod_spec.get("containers") if isinstance(pod_spec.get("containers"), list) else []
        for container in containers:
            cname = str(container.get("name", "container"))
            image = str(container.get("image", ""))
            security = container.get("securityContext") if isinstance(container.get("securityContext"), dict) else {}
            if image and (image.endswith(":latest") or ":" not in image):
                findings.append(make_finding(
                    "k8s-image-unpinned", "Container image is not pinned", "podscope", "medium", "Supply Chain",
                    "The container image uses latest or has no explicit tag.",
                    "Deployments may change without review when the moving tag is updated.",
                    "Pin images to immutable tags or digests.",
                    resource_type=kind, resource_name=f"{name}/{cname}", file_path=filename,
                    field_path="spec.containers[].image", evidence=image,
                    safer_example="image: nginx:1.27.4", tags=["kubernetes", "supply-chain"]))
            if security.get("privileged") is True:
                findings.append(make_finding(
                    "k8s-privileged-container", "Privileged container detected", "podscope", "critical", "Runtime Security",
                    "The container is configured as privileged.",
                    "Privileged containers can break container isolation and access host-level capabilities.",
                    "Remove privileged mode and grant only the minimum required Linux capabilities.",
                    resource_type=kind, resource_name=f"{name}/{cname}", file_path=filename,
                    field_path="spec.containers[].securityContext.privileged", evidence="privileged: true",
                    safer_example="securityContext:\n  privileged: false\n  allowPrivilegeEscalation: false",
                    tags=["kubernetes", "runtime"]))
            if run_as_non_root is not True and security.get("runAsNonRoot") is not True:
                findings.append(make_finding(
                    "k8s-run-as-root", "Container may run as root", "podscope", "medium", "Runtime Security",
                    "No runAsNonRoot guard is set for the container or pod.",
                    "Without an explicit guard the container can start as the root user.",
                    "Set securityContext.runAsNonRoot to true and define a non-zero runAsUser.",
                    resource_type=kind, resource_name=f"{name}/{cname}", file_path=filename,
                    field_path="spec.containers[].securityContext.runAsNonRoot",
                    safer_example="securityContext:\n  runAsNonRoot: true\n  runAsUser: 10001",
                    confidence=0.6, tags=["kubernetes", "runtime"]))
            resources_block = container.get("resources") if isinstance(container.get("resources"), dict) else {}
            if not resources_block.get("limits"):
                findings.append(make_finding(
                    "k8s-no-resource-limits", "Missing resource limits", "podscope", "low", "Reliability",
                    "The container does not declare CPU or memory limits.",
                    "Unbounded workloads can exhaust node resources and cause noisy-neighbor incidents.",
                    "Define resources.limits and resources.requests for predictable scheduling.",
                    resource_type=kind, resource_name=f"{name}/{cname}", file_path=filename,
                    field_path="spec.containers[].resources.limits",
                    safer_example="resources:\n  limits:\n    cpu: \"500m\"\n    memory: \"256Mi\"",
                    confidence=0.7, tags=["kubernetes", "reliability"]))
    return findings, resources


def analyze_dockyard(content: str, filename: Optional[str] = None) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources = [ResourceSummary(type="Dockerfile", name=filename or "container-build", risk_hint="container build file")]
    has_user = False
    has_healthcheck = "healthcheck" in content.lower()
    for number, line in enumerate(content.splitlines(), start=1):
        clean = line.strip()
        lower = clean.lower()
        parts = clean.split()
        if lower.startswith("from ") and len(parts) >= 2:
            image = parts[1]
            if image.endswith(":latest") or ":" not in image:
                findings.append(make_finding(
                    "docker-base-unpinned", "Base image is not pinned", "dockyard", "medium", "Container Build",
                    "The Dockerfile uses latest or an unpinned base image.",
                    "Build output can drift between rebuilds without review.",
                    "Pin the base image to a version or digest.",
                    file_path=filename, line=number, evidence=clean,
                    safer_example="FROM python:3.12-slim", tags=["docker", "supply-chain"]))
        if lower.startswith("user "):
            has_user = True
            if lower in ["user root", "user 0"]:
                findings.append(make_finding(
                    "docker-root-user", "Container explicitly runs as root", "dockyard", "medium", "Runtime Security",
                    "The Dockerfile sets the runtime user to root.",
                    "A compromised process has broader filesystem and privilege impact.",
                    "Create and use a dedicated non-root user.",
                    file_path=filename, line=number, evidence=clean,
                    safer_example="RUN useradd -r appuser\nUSER appuser", tags=["docker", "runtime"]))
        if "curl" in lower and "|" in lower and ("sh" in lower or "bash" in lower):
            findings.append(make_finding(
                "docker-curl-pipe-shell", "Remote script piped to shell", "dockyard", "high", "Supply Chain",
                "The build downloads remote code and pipes it directly to a shell.",
                "Remote content can change or be intercepted before execution.",
                "Download, verify checksum or signature, then execute only trusted content.",
                file_path=filename, line=number, evidence=clean, tags=["docker", "supply-chain"]))
        if re.search(r"(?i)(secret|token|password|api[_-]?key)\s*=", clean) and lower.startswith(("env ", "arg ")):
            findings.append(make_finding(
                "docker-secret-in-build", "Secret in build instruction", "dockyard", "high", "Secrets",
                "A credential-like value appears in an ENV or ARG instruction.",
                "Secrets baked into image layers persist in the image history.",
                "Use build secrets or runtime secret mounts instead of ENV or ARG.",
                file_path=filename, line=number, evidence=clean, confidence=0.7, tags=["docker", "secrets"]))
    if not has_user:
        findings.append(make_finding(
            "docker-no-user", "No non-root runtime user configured", "dockyard", "medium", "Runtime Security",
            "The Dockerfile does not define a non-root runtime user.",
            "Most container runtimes default to root when USER is absent.",
            "Add a dedicated non-root user and switch to it before CMD.",
            file_path=filename, evidence="USER directive missing",
            safer_example="RUN useradd -r appuser\nUSER appuser", confidence=0.7, tags=["docker", "runtime"]))
    if not has_healthcheck:
        findings.append(make_finding(
            "docker-no-healthcheck", "No container HEALTHCHECK defined", "dockyard", "low", "Reliability",
            "The Dockerfile does not define a HEALTHCHECK instruction.",
            "Orchestrators cannot tell whether the container is actually serving traffic.",
            "Add a HEALTHCHECK that probes the application's readiness endpoint.",
            file_path=filename, evidence="HEALTHCHECK missing",
            safer_example="HEALTHCHECK CMD curl -f http://localhost:8080/health || exit 1",
            confidence=0.6, tags=["docker", "reliability"]))
    return findings, resources


def analyze_gatehouse(content: str, filename: Optional[str] = None) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources = [ResourceSummary(type="Pipeline", name=filename or "ci-cd-workflow", risk_hint="pipeline definition")]
    lower_content = content.lower()
    for number, line in enumerate(content.splitlines(), start=1):
        clean = line.strip()
        lower = clean.lower()
        if "uses:" in lower and "@" in clean:
            ref = clean.split("@", 1)[1].strip().strip('"').strip("'")
            if ref in ["main", "master"] or re.match(r"^v?\d", ref):
                findings.append(make_finding(
                    "cicd-unpinned-action", "Action reference is not pinned to a commit SHA", "gatehouse", "medium", "Supply Chain",
                    "A CI/CD action uses a mutable tag or branch reference.",
                    "The referenced code may change without review.",
                    "Pin third-party actions to a full commit SHA and review updates intentionally.",
                    file_path=filename, line=number, evidence=clean,
                    safer_example="uses: actions/checkout@8ade135a41bc03ea155e62e844d188df1ea18608", tags=["ci-cd", "supply-chain"]))
        if "pull_request_target" in lower:
            findings.append(make_finding(
                "cicd-pull-request-target", "pull_request_target event detected", "gatehouse", "high", "CI/CD",
                "The workflow uses pull_request_target.",
                "Untrusted pull request code can interact with privileged workflow context.",
                "Use pull_request for untrusted code or strictly isolate checkout and secret usage.",
                file_path=filename, line=number, evidence=clean, tags=["ci-cd", "trust-boundary"]))
        if "echo" in lower and ("secret" in lower or "token" in lower or "password" in lower):
            findings.append(make_finding(
                "cicd-secret-echo", "Possible secret echo in pipeline", "gatehouse", "high", "Secrets",
                "A pipeline command appears to echo a sensitive value.",
                "Secrets may be exposed in build logs.",
                "Avoid printing secrets and rely on masked secret handling.",
                file_path=filename, line=number, evidence=clean, confidence=0.7, tags=["ci-cd", "secrets"]))
        if "curl" in lower and "|" in lower and ("sh" in lower or "bash" in lower):
            findings.append(make_finding(
                "cicd-curl-pipe-shell", "Remote install script in pipeline", "gatehouse", "high", "Supply Chain",
                "The pipeline downloads and executes a remote script.",
                "Pipeline execution can be hijacked through remote content changes.",
                "Use pinned releases and verify checksums before execution.",
                file_path=filename, line=number, evidence=clean, tags=["ci-cd", "supply-chain"]))
    if "permissions: write-all" in lower_content or re.search(r"permissions:\s*write-all", lower_content):
        findings.append(make_finding(
            "cicd-broad-permissions", "Workflow grants write-all permissions", "gatehouse", "medium", "IAM & Permissions",
            "The workflow token is granted write-all permissions.",
            "An over-privileged token increases blast radius if a step is compromised.",
            "Scope permissions to the minimum required, defaulting to contents: read.",
            file_path=filename, evidence="permissions: write-all",
            safer_example="permissions:\n  contents: read", tags=["ci-cd", "iam"]))
    return findings, resources


def analyze_stacklint(content: str, filename: Optional[str] = None) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources: list[ResourceSummary] = []
    for match in re.finditer(r'resource\s+"([^"]+)"\s+"([^"]+)"', content):
        resources.append(ResourceSummary(type=match.group(1), name=match.group(2), risk_hint="terraform resource"))
    sensitive_ports = ["22", "3389", "5432", "3306", "6379", "27017"]
    for number, line in enumerate(content.splitlines(), start=1):
        clean = line.strip()
        lower = clean.lower()
        if "0.0.0.0/0" in clean and any(port in content for port in sensitive_ports):
            findings.append(make_finding(
                "iac-public-ingress", "Public ingress to sensitive service", "stacklint", "high", "Network Exposure",
                "The IaC appears to expose a sensitive service to the public internet.",
                "Attackers can scan and attempt direct access to infrastructure services.",
                "Restrict CIDR ranges and use private networking, a VPN, or identity-aware access.",
                file_path=filename, line=number, evidence=clean,
                safer_example='cidr_blocks = ["10.0.0.0/16"]', tags=["iac", "network"]))
        if "acl" in lower and "public" in lower:
            findings.append(make_finding(
                "iac-public-storage", "Public storage ACL", "stacklint", "high", "Storage",
                "The IaC config appears to set a public storage ACL.",
                "Objects may become publicly readable or writable.",
                "Block public access and use explicit least-privilege policies.",
                file_path=filename, line=number, evidence=clean, tags=["iac", "storage"]))
        if "publicly_accessible" in lower and "true" in lower:
            findings.append(make_finding(
                "iac-public-database", "Public database exposure", "stacklint", "critical", "Network Exposure",
                "The database resource is configured as publicly accessible.",
                "A database exposed to the internet has a high compromise risk.",
                "Place databases in private subnets and restrict access through application tiers.",
                file_path=filename, line=number, evidence=clean,
                safer_example="publicly_accessible = false", tags=["iac", "network", "database"]))
        if ("encrypted" in lower and "false" in lower) or ("encryption" in lower and "disabled" in lower):
            findings.append(make_finding(
                "iac-unencrypted-storage", "Storage encryption disabled", "stacklint", "medium", "Storage",
                "A storage resource appears to have encryption disabled.",
                "Data at rest may be readable if the underlying media is exposed.",
                "Enable encryption at rest using a managed or customer-managed key.",
                file_path=filename, line=number, evidence=clean,
                safer_example="encrypted = true", confidence=0.7, tags=["iac", "storage"]))
        if "privileged:" in lower and "true" in lower:
            findings.append(make_finding(
                "iac-compose-privileged", "Privileged compose service", "stacklint", "high", "Runtime Security",
                "A Docker Compose service is configured as privileged.",
                "The service may access host capabilities beyond container boundaries.",
                "Remove privileged mode and grant only required capabilities.",
                file_path=filename, line=number, evidence=clean, tags=["iac", "runtime"]))
        if re.search(r'(actions|resources?)\s*=\s*\[?\s*"\*"', lower) or '"action": "*"' in lower or '"resource": "*"' in lower:
            findings.append(make_finding(
                "iac-iam-wildcard", "IAM policy uses a wildcard", "stacklint", "high", "IAM & Permissions",
                "An IAM policy grants wildcard action or resource access.",
                "Wildcard grants violate least privilege and widen blast radius on compromise.",
                "Scope the policy to the specific actions and resources the workload needs.",
                file_path=filename, line=number, evidence=clean,
                safer_example='actions = ["s3:GetObject"]', confidence=0.75, tags=["iac", "iam"]))
    if not resources and "services:" in content.lower():
        for doc in parse_yaml_documents(content):
            services = doc.get("services") if isinstance(doc, dict) and isinstance(doc.get("services"), dict) else {}
            for name in services:
                resources.append(ResourceSummary(type="compose-service", name=str(name), risk_hint="docker compose service"))
    return findings, resources


def analyze_tracepack(content: str, filename: Optional[str] = None) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources: list[ResourceSummary] = []
    package = parse_json(content)
    if package:
        for scope in ["dependencies", "devDependencies"]:
            deps = package.get(scope) if isinstance(package.get(scope), dict) else {}
            for name, version in deps.items():
                resources.append(ResourceSummary(type=scope, name=str(name), risk_hint=str(version)))
                if str(version).startswith(("^", "~", "*")) or str(version) in ["latest", ""]:
                    findings.append(make_finding(
                        "dep-floating-version", "Dependency version is not tightly pinned", "tracepack", "medium", "Dependency Hygiene",
                        "The dependency uses a broad or floating version range.",
                        "Builds may resolve different versions over time and reduce reproducibility.",
                        "Pin dependency versions and update through a controlled process.",
                        resource_type=scope, resource_name=str(name), file_path=filename,
                        evidence=f"{name}: {version}", confidence=0.7, tags=["dependencies"]))
        scripts = package.get("scripts") if isinstance(package.get("scripts"), dict) else {}
        for name, command in scripts.items():
            lower = str(command).lower()
            if "curl" in lower and "|" in lower and ("sh" in lower or "bash" in lower):
                findings.append(make_finding(
                    "dep-install-script", "Package script downloads and executes remote code", "tracepack", "high", "Supply Chain",
                    "A package script pipes remote content into a shell.",
                    "Install or build scripts can execute attacker-controlled code.",
                    "Replace remote shell execution with pinned and verified tooling.",
                    resource_type="script", resource_name=str(name), file_path=filename,
                    evidence=str(command), tags=["dependencies", "supply-chain"]))
    secret_patterns = [
        r"(?i)(password|passwd|token|secret|api_key|apikey|access_key|private_key|client_secret)\s*[:=]\s*[^\s\"']{8,}",
        r"(?i)bearer\s+[a-z0-9._\-]{16,}",
    ]
    for number, line in enumerate(content.splitlines(), start=1):
        if re.search(r"AKIA[0-9A-Z]{12,20}", line):
            findings.append(make_finding(
                "secret-aws-key", "AWS access key detected", "tracepack", "critical", "Secrets",
                "The input contains a value that matches the AWS access key format.",
                "Exposed cloud keys can lead to full account compromise.",
                "Revoke the key immediately, rotate credentials, and move secrets to a managed store.",
                file_path=filename, line=number, evidence=line, confidence=0.9, tags=["secrets", "cloud"]))
            continue
        if any(re.search(pattern, line) for pattern in secret_patterns):
            findings.append(make_finding(
                "secret-like-value", "Secret-like value detected", "tracepack", "high", "Secrets",
                "The input contains a value that looks like a secret or credential.",
                "Secrets in repositories or build logs can lead to account or infrastructure compromise.",
                "Move secrets to a managed secret store and rotate exposed credentials.",
                file_path=filename, line=number, evidence=line, confidence=0.85, tags=["secrets"]))
            continue
        stripped = line.strip()
        if stripped and not stripped.startswith(("#", "{", "}")) and "==" not in stripped and any(mark in stripped for mark in [">=", "<=", "~="]):
            findings.append(make_finding(
                "dep-python-unpinned", "Python dependency is not exactly pinned", "tracepack", "medium", "Dependency Hygiene",
                "A Python dependency uses a range instead of an exact version.",
                "Builds can resolve different dependency versions over time.",
                "Use exact versions and manage upgrades through automation.",
                file_path=filename, line=number, evidence=stripped,
                safer_example="requests==2.32.3", confidence=0.7, tags=["dependencies"]))
    return findings, resources


def analyze_signalbook(content: str, filename: Optional[str] = None) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources: list[ResourceSummary] = []
    docs = parse_yaml_documents(content)
    alerts_seen = 0
    for doc in docs:
        groups = doc.get("groups") if isinstance(doc.get("groups"), list) else []
        for group in groups:
            rules = group.get("rules") if isinstance(group, dict) and isinstance(group.get("rules"), list) else []
            for rule in rules:
                if not isinstance(rule, dict) or "alert" not in rule:
                    continue
                alerts_seen += 1
                alert_name = str(rule.get("alert", "alert"))
                resources.append(ResourceSummary(type="alert", name=alert_name, risk_hint="prometheus alert"))
                labels = rule.get("labels") if isinstance(rule.get("labels"), dict) else {}
                annotations = rule.get("annotations") if isinstance(rule.get("annotations"), dict) else {}
                if not rule.get("for"):
                    findings.append(make_finding(
                        "obs-no-for-duration", "Alert has no for duration", "signalbook", "medium", "Observability",
                        f"Alert '{alert_name}' fires immediately with no for clause.",
                        "Instant alerts are noisy and cause alert fatigue on transient spikes.",
                        "Add a for duration so the condition must hold before firing.",
                        resource_type="alert", resource_name=alert_name, file_path=filename,
                        field_path="groups[].rules[].for", safer_example="for: 5m",
                        confidence=0.7, tags=["observability", "alerting"]))
                if not labels.get("severity"):
                    findings.append(make_finding(
                        "obs-no-severity-label", "Alert missing severity label", "signalbook", "low", "Observability",
                        f"Alert '{alert_name}' has no severity label.",
                        "Without a severity label the alert cannot be routed or prioritized.",
                        "Add a severity label such as critical, warning, or info.",
                        resource_type="alert", resource_name=alert_name, file_path=filename,
                        field_path="groups[].rules[].labels.severity",
                        safer_example="labels:\n  severity: critical", confidence=0.7, tags=["observability"]))
                if not (annotations.get("runbook_url") or annotations.get("runbook") or annotations.get("summary")):
                    findings.append(make_finding(
                        "obs-no-runbook", "Alert missing runbook or summary", "signalbook", "low", "Observability",
                        f"Alert '{alert_name}' has no runbook link or summary annotation.",
                        "Responders lack context and next steps when the alert fires.",
                        "Add a summary and a runbook_url annotation pointing to the response steps.",
                        resource_type="alert", resource_name=alert_name, file_path=filename,
                        field_path="groups[].rules[].annotations.runbook_url",
                        safer_example="annotations:\n  summary: ...\n  runbook_url: https://runbooks/...",
                        confidence=0.65, tags=["observability", "runbook"]))
    if alerts_seen and "slo" not in content.lower() and "error_budget" not in content.lower():
        findings.append(make_finding(
            "obs-no-slo", "No SLO or error budget defined", "signalbook", "medium", "Reliability",
            "The observability config defines alerts but no SLO or error budget.",
            "Without an SLO there is no objective signal for reliability or release decisions.",
            "Define an SLO target and track the error budget for the service.",
            file_path=filename, field_path="slo", confidence=0.6, tags=["observability", "slo"]))
    if not resources:
        resources.append(ResourceSummary(type="observability", name=filename or "signals", risk_hint="observability config"))
    return findings, resources


def _coerce_list(value) -> list:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return list(value.values())
    return []


def analyze_cloudposture(content: str, filename: Optional[str] = None) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources: list[ResourceSummary] = []
    data = parse_json(content)
    if not data:
        docs = parse_yaml_documents(content)
        data = docs[0] if docs else {}

    buckets = _coerce_list(data.get("buckets") or data.get("storage"))
    for bucket in buckets:
        if not isinstance(bucket, dict):
            continue
        name = str(bucket.get("name", "bucket"))
        resources.append(ResourceSummary(type="storage", name=name, risk_hint="cloud storage"))
        if bucket.get("public") is True or str(bucket.get("acl", "")).lower() in ("public", "public-read", "public-read-write"):
            findings.append(make_finding(
                "cloud-public-bucket", "Public storage bucket", "cloudposture", "high", "Cloud Posture",
                f"Storage bucket '{name}' allows public access.",
                "Public buckets can leak data and are a common cause of cloud breaches.",
                "Block public access and grant access through scoped policies only.",
                resource_type="storage", resource_name=name, file_path=filename,
                field_path="buckets[].public", confidence=0.85, tags=["cloud", "storage"]))
        if bucket.get("encryption") is False or str(bucket.get("encryption", "")).lower() == "disabled":
            findings.append(make_finding(
                "cloud-no-encryption", "Storage encryption disabled", "cloudposture", "medium", "Storage",
                f"Storage bucket '{name}' has encryption at rest disabled.",
                "Unencrypted data at rest is exposed if the storage medium is compromised.",
                "Enable default encryption with a managed or customer-managed key.",
                resource_type="storage", resource_name=name, file_path=filename,
                field_path="buckets[].encryption", confidence=0.8, tags=["cloud", "storage"]))
        if bucket.get("logging") is False:
            findings.append(make_finding(
                "cloud-no-logging", "Access logging disabled", "cloudposture", "medium", "Cloud Posture",
                f"Storage bucket '{name}' has access logging disabled.",
                "Without access logs, unauthorized access cannot be detected or investigated.",
                "Enable access logging and ship logs to a central, retained location.",
                resource_type="storage", resource_name=name, file_path=filename,
                field_path="buckets[].logging", confidence=0.7, tags=["cloud", "logging"]))

    groups = _coerce_list(data.get("security_groups") or data.get("securityGroups"))
    for group in groups:
        if not isinstance(group, dict):
            continue
        gname = str(group.get("name", "security-group"))
        resources.append(ResourceSummary(type="security-group", name=gname, risk_hint="network"))
        for rule in _coerce_list(group.get("ingress")):
            cidr = str(rule.get("cidr", "")) if isinstance(rule, dict) else ""
            if cidr in ("0.0.0.0/0", "::/0"):
                port = rule.get("port", "any") if isinstance(rule, dict) else "any"
                findings.append(make_finding(
                    "cloud-open-security-group", "Security group open to the internet", "cloudposture", "high", "Network Exposure",
                    f"Security group '{gname}' exposes port {port} to {cidr}.",
                    "Internet-facing ports are scanned and attacked continuously.",
                    "Restrict ingress to known CIDR ranges or an identity-aware proxy.",
                    resource_type="security-group", resource_name=gname, file_path=filename,
                    field_path="security_groups[].ingress[].cidr", confidence=0.85, tags=["cloud", "network"]))

    identities = _coerce_list(data.get("identities") or data.get("iam"))
    for identity in identities:
        if not isinstance(identity, dict):
            continue
        iname = str(identity.get("name", "identity"))
        resources.append(ResourceSummary(type="identity", name=iname, risk_hint="iam identity"))
        if identity.get("admin") is True or str(identity.get("policy", "")) == "*" or "*" in _coerce_list(identity.get("actions")):
            findings.append(make_finding(
                "cloud-iam-admin", "Over-privileged identity", "cloudposture", "high", "IAM & Permissions",
                f"Identity '{iname}' has administrator-level access.",
                "Over-privileged identities dramatically increase blast radius on compromise.",
                "Apply least privilege and scope permissions to required actions only.",
                resource_type="identity", resource_name=iname, file_path=filename,
                field_path="identities[].admin", confidence=0.8, tags=["cloud", "iam"]))

    if data.get("logging") is False or str(data.get("cloudtrail", "")).lower() == "disabled":
        findings.append(make_finding(
            "cloud-no-logging", "Account logging disabled", "cloudposture", "medium", "Cloud Posture",
            "Account-level audit logging appears to be disabled.",
            "Without audit logging, account activity cannot be monitored or investigated.",
            "Enable account-wide audit logging and retain logs centrally.",
            file_path=filename, field_path="logging", confidence=0.7, tags=["cloud", "logging"]))

    if not resources:
        resources.append(ResourceSummary(type="cloud-account", name=filename or "inventory", risk_hint="cloud inventory"))
    return findings, resources

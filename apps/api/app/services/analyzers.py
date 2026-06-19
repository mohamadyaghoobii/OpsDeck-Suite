import re
from app.schemas import Finding, ResourceSummary
from app.services.detection import parse_json, parse_yaml_documents
from app.services.redaction import redact_line


def finding(id: str, title: str, module: str, severity: str, category: str, description: str, impact: str, remediation: str, resource: str | None = None, location: str | None = None, evidence: str | None = None, safer_example: str | None = None, confidence: float = 0.8) -> Finding:
    return Finding(id=id, title=title, module=module, severity=severity, status="fail", category=category, resource=resource, location=location, evidence=redact_line(evidence or "") if evidence else None, description=description, impact=impact, remediation=remediation, safer_example=safer_example, confidence=confidence)


def analyze_podscope(content: str) -> tuple[list[Finding], list[ResourceSummary]]:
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
            findings.append(finding("k8s-001", "Host network is enabled", "podscope", "high", "Kubernetes Runtime", "The workload uses the host network namespace.", "A compromised pod may reach services bound to the node network.", "Disable hostNetwork unless the workload has a clear infrastructure requirement.", resource=f"{kind}/{name}", evidence="hostNetwork: true"))
        containers = pod_spec.get("containers") if isinstance(pod_spec.get("containers"), list) else []
        for container in containers:
            cname = str(container.get("name", "container"))
            image = str(container.get("image", ""))
            if image.endswith(":latest") or ":" not in image:
                findings.append(finding("k8s-002", "Container image is not pinned", "podscope", "medium", "Kubernetes Supply Chain", "The container image uses latest or has no explicit tag.", "Deployments may change without review when the tag moves.", "Pin images to immutable tags or digests.", resource=f"{kind}/{name}/{cname}", evidence=image))
            security = container.get("securityContext") if isinstance(container.get("securityContext"), dict) else {}
            if security.get("privileged") is True:
                findings.append(finding("k8s-003", "Privileged container detected", "podscope", "critical", "Kubernetes Runtime", "The container is configured as privileged.", "Privileged containers can break container isolation and access host-level capabilities.", "Remove privileged mode and grant only the minimum required capabilities.", resource=f"{kind}/{name}/{cname}", evidence="privileged: true"))
    return findings, resources


def analyze_dockyard(content: str) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources = [ResourceSummary(type="Dockerfile", name="container-build", risk_hint="container build file")]
    lines = content.splitlines()
    has_user = False
    for number, line in enumerate(lines, start=1):
        clean = line.strip()
        lower = clean.lower()
        if lower.startswith("from ") and (clean.endswith(":latest") or ":" not in clean.split()[1]):
            findings.append(finding("docker-001", "Base image is not pinned", "dockyard", "medium", "Container Build", "The Dockerfile uses latest or an unpinned base image.", "Build output can change without review.", "Pin the base image to a version or digest.", location=f"line {number}", evidence=clean, safer_example="FROM python:3.12-slim"))
        if lower.startswith("user "):
            has_user = True
            if lower in ["user root", "user 0"]:
                findings.append(finding("docker-002", "Container explicitly runs as root", "dockyard", "medium", "Container Runtime", "The Dockerfile sets the runtime user to root.", "A compromised process has a broader filesystem and privilege impact.", "Create and use a non-root user.", location=f"line {number}", evidence=clean, safer_example="USER appuser"))
        if "curl" in lower and "|" in lower and ("sh" in lower or "bash" in lower):
            findings.append(finding("docker-003", "Remote script piped to shell", "dockyard", "high", "Supply Chain", "The build downloads remote code and pipes it directly to a shell.", "Remote content can change or be intercepted before execution.", "Download, verify checksum or signature, then execute only trusted content.", location=f"line {number}", evidence=clean))
    if not has_user:
        findings.append(finding("docker-004", "No non-root runtime user configured", "dockyard", "medium", "Container Runtime", "The Dockerfile does not define a non-root runtime user.", "Most container runtimes default to root when USER is absent.", "Add a dedicated non-root user and switch to it before CMD.", evidence="USER missing"))
    return findings, resources


def analyze_gatehouse(content: str) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources = [ResourceSummary(type="Pipeline", name="ci-cd-workflow", risk_hint="pipeline definition")]
    for number, line in enumerate(content.splitlines(), start=1):
        clean = line.strip()
        lower = clean.lower()
        if "uses:" in lower and "@" in clean:
            ref = clean.split("@", 1)[1]
            if ref in ["main", "master"] or ref.startswith("v"):
                findings.append(finding("cicd-001", "Action reference is not pinned to a commit SHA", "gatehouse", "medium", "CI/CD Supply Chain", "A CI/CD action uses a mutable tag or branch reference.", "The referenced code may change without review.", "Pin third-party actions to a full commit SHA and review updates intentionally.", location=f"line {number}", evidence=clean))
        if "pull_request_target" in lower:
            findings.append(finding("cicd-002", "pull_request_target event detected", "gatehouse", "high", "CI/CD Trust Boundary", "The workflow uses pull_request_target.", "Untrusted pull request code can interact with privileged workflow context if not handled carefully.", "Use pull_request for untrusted code or strictly isolate checkout and secret usage.", location=f"line {number}", evidence=clean))
        if "echo" in lower and ("secret" in lower or "token" in lower or "password" in lower):
            findings.append(finding("cicd-003", "Possible secret echo in pipeline", "gatehouse", "high", "CI/CD Secrets", "A pipeline command appears to echo a sensitive value.", "Secrets may be exposed in build logs.", "Avoid printing secrets and rely on masked secret handling.", location=f"line {number}", evidence=clean))
        if "curl" in lower and "|" in lower and ("sh" in lower or "bash" in lower):
            findings.append(finding("cicd-004", "Remote install script in pipeline", "gatehouse", "high", "Supply Chain", "The pipeline downloads and executes a remote script.", "Pipeline execution can be hijacked through remote content changes.", "Use pinned releases and verify checksums before execution.", location=f"line {number}", evidence=clean))
    return findings, resources


def analyze_stacklint(content: str) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources: list[ResourceSummary] = []
    for match in re.finditer(r'resource\s+"([^"]+)"\s+"([^"]+)"', content):
        resources.append(ResourceSummary(type=match.group(1), name=match.group(2), risk_hint="terraform resource"))
    for number, line in enumerate(content.splitlines(), start=1):
        clean = line.strip()
        lower = clean.lower()
        if "0.0.0.0/0" in clean and any(port in content for port in ["22", "3389", "5432", "3306", "6379", "27017"]):
            findings.append(finding("iac-001", "Public ingress to sensitive service", "stacklint", "high", "Network Exposure", "The IaC appears to expose a sensitive service to the public internet.", "Attackers can scan and attempt direct access to infrastructure services.", "Restrict CIDR ranges, use private networking, VPN, or identity-aware access.", location=f"line {number}", evidence=clean))
        if "acl" in lower and "public" in lower:
            findings.append(finding("iac-002", "Public storage ACL", "stacklint", "high", "Storage", "The IaC config appears to set a public storage ACL.", "Objects may become publicly readable or writable.", "Block public access and use explicit least-privilege policies.", location=f"line {number}", evidence=clean))
        if "publicly_accessible" in lower and "true" in lower:
            findings.append(finding("iac-003", "Public database exposure", "stacklint", "critical", "Database", "The database resource is configured as publicly accessible.", "A database exposed to the internet has a high compromise risk.", "Place databases in private subnets and restrict access through application tiers.", location=f"line {number}", evidence=clean))
        if "privileged:" in lower and "true" in lower:
            findings.append(finding("iac-004", "Privileged compose service", "stacklint", "high", "Container Runtime", "A Docker Compose service is configured as privileged.", "The service may access host capabilities beyond container boundaries.", "Remove privileged mode and grant only required capabilities.", location=f"line {number}", evidence=clean))
    if not resources and "services:" in content.lower():
        docs = parse_yaml_documents(content)
        for doc in docs:
            services = doc.get("services") if isinstance(doc, dict) and isinstance(doc.get("services"), dict) else {}
            for name in services:
                resources.append(ResourceSummary(type="compose-service", name=str(name), risk_hint="docker compose service"))
    return findings, resources


def analyze_tracepack(content: str) -> tuple[list[Finding], list[ResourceSummary]]:
    findings: list[Finding] = []
    resources: list[ResourceSummary] = []
    package = parse_json(content)
    if package:
        for scope in ["dependencies", "devDependencies"]:
            deps = package.get(scope) if isinstance(package.get(scope), dict) else {}
            for name, version in deps.items():
                resources.append(ResourceSummary(type=scope, name=str(name), risk_hint=str(version)))
                if str(version).startswith(("^", "~", "*")) or str(version) in ["latest", ""]:
                    findings.append(finding("dep-001", "Dependency version is not tightly pinned", "tracepack", "medium", "Dependency Hygiene", "The dependency uses a broad or floating version range.", "Builds may resolve different versions over time.", "Pin dependency versions and update through a controlled process.", resource=str(name), evidence=f"{name}: {version}"))
        scripts = package.get("scripts") if isinstance(package.get("scripts"), dict) else {}
        for name, command in scripts.items():
            lower = str(command).lower()
            if "curl" in lower and "|" in lower and ("sh" in lower or "bash" in lower):
                findings.append(finding("dep-002", "Package script downloads and executes remote code", "tracepack", "high", "Supply Chain", "A package script pipes remote content into a shell.", "Install or build scripts can execute attacker-controlled code.", "Replace remote shell execution with pinned and verified tooling.", resource=str(name), evidence=str(command)))
    secret_patterns = [
        r"(?i)(password|passwd|token|secret|api_key|apikey|access_key|private_key|client_secret)\s*[:=]\s*[^\s\"']{8,}",
        r"AKIA[0-9A-Z]{12,20}",
        r"(?i)bearer\s+[a-z0-9._\-]{16,}",
    ]
    for number, line in enumerate(content.splitlines(), start=1):
        for pattern in secret_patterns:
            if re.search(pattern, line):
                findings.append(finding("sec-001", "Secret-like value detected", "tracepack", "high", "Secrets", "The input contains a value that looks like a secret or credential.", "Secrets in repositories or build logs can lead to account or infrastructure compromise.", "Move secrets to a managed secret store and rotate exposed credentials.", location=f"line {number}", evidence=line, confidence=0.85))
                break
        if re.match(r"^[a-zA-Z0-9_.\-]+\s*$", line.strip()) and "==" not in line and line.strip() and not line.strip().startswith("{"):
            if any(mark in line for mark in [">=", "<=", "~="]):
                findings.append(finding("dep-003", "Python dependency is not exactly pinned", "tracepack", "medium", "Dependency Hygiene", "A Python dependency uses a range instead of an exact version.", "Builds can resolve different dependency versions over time.", "Use exact versions and manage upgrades through automation.", location=f"line {number}", evidence=line))
    return findings, resources

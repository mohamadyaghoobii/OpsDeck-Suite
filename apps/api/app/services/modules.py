from app.schemas import ModuleInfo, RuleInfo

MODULES = [
    ModuleInfo(id="podscope", name="Podscope", repository="https://github.com/mohamadyaghoobii/Podscope", status="active", purpose="Kubernetes manifest review", input_types=["yaml", "yml"]),
    ModuleInfo(id="dockyard", name="Dockyard", repository="https://github.com/mohamadyaghoobii/dockyard", status="active", purpose="Dockerfile and container build review", input_types=["Dockerfile"]),
    ModuleInfo(id="gatehouse", name="Gatehouse", repository="https://github.com/mohamadyaghoobii/Gatehouse", status="active", purpose="CI/CD pipeline review", input_types=["yaml", "yml", "Jenkinsfile"]),
    ModuleInfo(id="stacklint", name="Stacklint", repository="https://github.com/mohamadyaghoobii/Stacklint", status="active", purpose="Terraform and IaC review", input_types=["tf", "yaml", "yml"]),
    ModuleInfo(id="tracepack", name="Tracepack", repository="https://github.com/mohamadyaghoobii/Tracepack", status="active", purpose="Secrets, dependencies, and SBOM review", input_types=["json", "txt", "env"]),
    ModuleInfo(id="signalbook", name="Signalbook", repository=None, status="planned", purpose="Observability and runbook generation", input_types=["yaml", "json", "markdown"]),
    ModuleInfo(id="cloudposture", name="Cloud Posture Lite", repository=None, status="planned", purpose="Cloud configuration posture review", input_types=["json", "yaml", "tf"]),
    ModuleInfo(id="reportbuilder", name="Report Builder", repository=None, status="planned", purpose="Executive and technical report generation", input_types=["json"]),
]

RULES = [
    RuleInfo(id="k8s-privileged-container", module="podscope", title="Privileged Kubernetes container", severity="critical", category="Kubernetes Runtime"),
    RuleInfo(id="k8s-host-network", module="podscope", title="Host network enabled", severity="high", category="Kubernetes Runtime"),
    RuleInfo(id="docker-latest-tag", module="dockyard", title="Floating latest image tag", severity="medium", category="Container Build"),
    RuleInfo(id="docker-root-user", module="dockyard", title="Container runs as root", severity="medium", category="Container Build"),
    RuleInfo(id="cicd-unpinned-action", module="gatehouse", title="Unpinned CI/CD action", severity="medium", category="CI/CD Supply Chain"),
    RuleInfo(id="cicd-secret-echo", module="gatehouse", title="Secret echoed in pipeline", severity="high", category="CI/CD Secrets"),
    RuleInfo(id="iac-public-ingress", module="stacklint", title="Public network exposure", severity="high", category="Network Exposure"),
    RuleInfo(id="iac-public-storage", module="stacklint", title="Public storage configuration", severity="high", category="Storage"),
    RuleInfo(id="secret-like-value", module="tracepack", title="Secret-like value detected", severity="high", category="Secrets"),
    RuleInfo(id="dependency-unpinned", module="tracepack", title="Unpinned dependency", severity="medium", category="Dependency Hygiene"),
]

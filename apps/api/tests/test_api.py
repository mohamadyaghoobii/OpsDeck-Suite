from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def analyze(module: str, content: str, filename: str = "input.txt"):
    return client.post("/api/analyze", json={
        "module": module,
        "content": content,
        "filename": filename,
        "project_name": "pytest",
    })


def test_health_and_ready():
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["ai_provider"] == "none"


def test_modules_registry_has_active_and_planned():
    body = client.get("/api/modules").json()
    ids = {module["id"] for module in body["modules"]}
    assert {"podscope", "dockyard", "gatehouse", "stacklint", "tracepack"}.issubset(ids)
    assert {"signalbook", "cloudposture", "reportbuilder"}.issubset(ids)
    statuses = {module["status"] for module in body["modules"]}
    assert "active" in statuses and "planned" in statuses
    assert body["categories"]


def test_rules_endpoint():
    body = client.get("/api/rules").json()
    assert len(body["rules"]) >= 10
    assert all({"id", "module", "severity", "category"} <= set(rule) for rule in body["rules"])


def test_examples_have_module_and_profile():
    body = client.get("/api/examples").json()
    assert body["examples"]
    sample = body["examples"][0]
    assert {"name", "content", "module", "profile", "input_type"} <= set(sample)


def test_podscope_detects_privileged_container():
    content = """
apiVersion: v1
kind: Pod
metadata:
  name: risky
spec:
  containers:
    - name: app
      image: nginx:latest
      securityContext:
        privileged: true
"""
    body = analyze("podscope", content, "pod.yaml").json()
    assert body["module"] == "podscope"
    assert any(item["severity"] == "critical" for item in body["findings"])
    assert any(item["rule_id"] == "k8s-privileged-container" for item in body["findings"])
    assert body["top_risks"]


def test_dockyard_detects_latest_and_missing_user():
    content = "FROM node:latest\nRUN npm install\nCMD [\"node\", \"app.js\"]"
    body = analyze("dockyard", content, "Dockerfile").json()
    assert body["score"] < 100
    assert len(body["findings"]) >= 2


def test_gatehouse_detects_unpinned_action():
    content = """
name: ci
on: pull_request_target
permissions: write-all
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
"""
    body = analyze("gatehouse", content, "workflow.yml").json()
    rule_ids = {item["rule_id"] for item in body["findings"]}
    assert "cicd-unpinned-action" in rule_ids
    assert "cicd-pull-request-target" in rule_ids


def test_stacklint_detects_public_database():
    content = 'resource "aws_db_instance" "main" {\n  publicly_accessible = true\n}'
    body = analyze("stacklint", content, "main.tf").json()
    assert any(item["severity"] == "critical" for item in body["findings"])


def test_tracepack_redacts_secret_like_value():
    content = "API_TOKEN=demo_token_1234567890abcdef\nrequests>=2.0"
    body = analyze("tracepack", content, ".env").json()
    evidence = " ".join(str(item.get("evidence")) for item in body["findings"])
    assert "demo_token_1234567890abcdef" not in evidence
    assert "[redacted]" in evidence


def test_auto_detection_routes_terraform():
    content = 'resource "aws_s3_bucket" "b" {\n  acl = "public-read"\n}'
    body = analyze("auto", content, "main.tf").json()
    assert body["module"] == "stacklint"
    assert body["input_type"] == "terraform"


def test_category_filter_drops_other_categories():
    content = "FROM node:latest\nRUN npm install"
    body = client.post("/api/analyze", json={
        "module": "dockyard",
        "content": content,
        "filename": "Dockerfile",
        "categories": ["Container Build"],
    }).json()
    assert body["findings"]
    assert all(item["category"] == "Container Build" for item in body["findings"])


def test_batch_analyze_merges_modules():
    body = client.post("/api/analyze/batch", json={
        "project_name": "pytest",
        "files": [
            {"filename": "Dockerfile", "content": "FROM node:latest"},
            {"filename": "main.tf", "content": 'resource "aws_db_instance" "m" {\n  publicly_accessible = true\n}'},
        ],
    }).json()
    assert len(body["results"]) == 2
    assert body["score"] <= 100
    assert body["module_counts"]


def test_markdown_report_endpoint():
    result = analyze("dockyard", "FROM alpine:latest", "Dockerfile").json()
    response = client.post("/api/report/markdown", json={"result": result})
    assert response.status_code == 200
    report = response.json()["report"]
    assert "OpsDeck Suite Report" in report
    assert "Executive Summary" in report
    assert "Remediation Roadmap" in report


def test_html_report_endpoint():
    result = analyze("dockyard", "FROM alpine:latest", "Dockerfile").json()
    response = client.post("/api/report/html", json={"result": result})
    assert response.status_code == 200
    assert "<table" in response.text


def test_ai_summarize_disabled_by_default():
    result = analyze("dockyard", "FROM alpine:latest", "Dockerfile").json()
    body = client.post("/api/ai/summarize", json={"result": result}).json()
    assert body["provider"] == "none"
    assert body["enabled"] is False
    assert body["output"]


def test_ai_remediate_redacts_evidence():
    result = analyze("tracepack", "API_TOKEN=demo_token_1234567890abcdef", ".env").json()
    finding = result["findings"][0]
    body = client.post("/api/ai/remediate", json={"finding": finding}).json()
    assert "demo_token_1234567890abcdef" not in body["output"]


def test_integration_schema_contract():
    body = client.get("/api/integration/schema").json()
    assert body["platform"] == "opsdeck-suite"
    assert "finding_fields" in body
    assert "webhook_example" in body


def test_registry_includes_core_and_embedded_modules():
    modules = {m["id"]: m for m in client.get("/api/modules").json()["modules"]}
    assert "opsdeck-core" in modules
    assert modules["opsdeck-core"]["analyzable"] is False
    for module_id in ("signalbook", "cloudposture"):
        assert modules[module_id]["status"] == "experimental"
        assert modules[module_id]["integration_mode"] == "embedded"
        assert modules[module_id]["rule_count"] > 0
    for module in modules.values():
        assert {"slug", "rule_categories", "source_repository"} <= set(module)


def test_signalbook_flags_alert_quality():
    content = """
groups:
  - name: payments
    rules:
      - alert: HighErrorRate
        expr: sum(rate(http_requests_total{status=~"5.."}[5m])) > 0
"""
    body = analyze("signalbook", content, "alerts.yml").json()
    assert body["module"] == "signalbook"
    rule_ids = {item["rule_id"] for item in body["findings"]}
    assert "obs-no-for-duration" in rule_ids
    assert "obs-no-severity-label" in rule_ids


def test_signalbook_hardened_alert_is_clean():
    content = """
# slo: 99.9%
groups:
  - name: payments
    rules:
      - alert: HighErrorRate
        expr: sum(rate(http_requests_total{status=~"5.."}[5m])) > 0.01
        for: 10m
        labels:
          severity: critical
        annotations:
          summary: too many errors
          runbook_url: https://runbooks/payments
"""
    body = analyze("signalbook", content, "alerts.yml").json()
    assert body["score"] == 100
    assert body["findings"] == []


def test_cloudposture_flags_public_bucket_and_open_sg():
    content = '{"buckets":[{"name":"x","public":true,"encryption":false}],"security_groups":[{"name":"sg","ingress":[{"port":22,"cidr":"0.0.0.0/0"}]}],"identities":[{"name":"a","admin":true}]}'
    body = analyze("cloudposture", content, "aws.json").json()
    rule_ids = {item["rule_id"] for item in body["findings"]}
    assert {"cloud-public-bucket", "cloud-open-security-group", "cloud-iam-admin"} <= rule_ids


def test_auto_detection_routes_signalbook_and_cloud():
    alerts = analyze("auto", "groups:\n  - name: x\n    rules:\n      - alert: A\n        expr: up == 0\n", "alerts.yml").json()
    assert alerts["module"] == "signalbook"
    cloud = analyze("auto", '{"buckets":[{"name":"b","public":true}]}', "cloud-aws.json").json()
    assert cloud["module"] == "cloudposture"


def test_batch_honors_per_file_module():
    body = client.post("/api/analyze/batch", json={
        "project_name": "pytest",
        "files": [
            {"filename": "Dockerfile", "content": "FROM node:latest", "module": "dockyard"},
            {"filename": "alerts.yml", "content": "groups:\n  - name: x\n    rules:\n      - alert: A\n        expr: up == 0\n", "module": "signalbook"},
        ],
    }).json()
    modules = {result["module"] for result in body["results"]}
    assert modules == {"dockyard", "signalbook"}


def test_new_categories_present():
    categories = client.get("/api/modules").json()["categories"]
    assert "Cost & Hygiene" in categories
    assert "Maintainability" in categories

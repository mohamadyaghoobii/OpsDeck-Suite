from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def analyze(module: str, content: str, filename: str = "input.txt"):
    return client.post("/api/analyze", json={"module": module, "content": content, "filename": filename, "project_name": "pytest"})


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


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
    response = analyze("podscope", content, "pod.yaml")
    body = response.json()
    assert response.status_code == 200
    assert body["module"] == "podscope"
    assert any(item["severity"] == "critical" for item in body["findings"])


def test_dockyard_detects_latest_and_missing_user():
    content = "FROM node:latest\nRUN npm install\nCMD [\"node\", \"app.js\"]"
    response = analyze("dockyard", content, "Dockerfile")
    body = response.json()
    assert response.status_code == 200
    assert body["score"] < 100
    assert len(body["findings"]) >= 2


def test_gatehouse_detects_unpinned_action():
    content = """
name: ci
on: pull_request_target
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
"""
    response = analyze("gatehouse", content, "workflow.yml")
    body = response.json()
    assert response.status_code == 200
    assert any(item["id"] == "cicd-001" for item in body["findings"])


def test_stacklint_detects_public_rds():
    content = 'resource "aws_db_instance" "main" {\n  publicly_accessible = true\n}'
    response = analyze("stacklint", content, "main.tf")
    body = response.json()
    assert response.status_code == 200
    assert any(item["severity"] == "critical" for item in body["findings"])


def test_tracepack_redacts_secret_like_value():
    content = "API_TOKEN=demo_token_1234567890abcdef\nrequests>=2.0"
    response = analyze("tracepack", content, ".env")
    body = response.json()
    assert response.status_code == 200
    evidence = " ".join(str(item.get("evidence")) for item in body["findings"])
    assert "demo_token_1234567890abcdef" not in evidence
    assert "[redacted]" in evidence


def test_markdown_report_endpoint():
    result = analyze("dockyard", "FROM alpine:latest", "Dockerfile").json()
    response = client.post("/api/report/markdown", json={"result": result})
    assert response.status_code == 200
    assert "OpsDeck Suite Report" in response.json()["report"]

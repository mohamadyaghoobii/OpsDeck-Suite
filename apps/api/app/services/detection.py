import json
import re
import yaml


def detect_module(content: str, filename: str | None) -> str:
    name = (filename or "").lower()
    text = content.lower()
    if name.endswith(".tf") or "resource \"aws_" in text or "terraform {" in text:
        return "stacklint"
    if "dockerfile" in name or re.search(r"(?m)^from\s+", text):
        return "dockyard"
    if "jenkinsfile" in name or "github/workflows" in name or "stages:" in text or "jobs:" in text and "runs-on" in text:
        return "gatehouse"
    if name.endswith("package.json") or name.endswith("requirements.txt") or name.endswith(".env") or "dependencies" in text or "api_key" in text:
        return "tracepack"
    if "apiversion:" in text and "kind:" in text:
        return "podscope"
    return "tracepack"


def parse_yaml_documents(content: str) -> list[dict]:
    try:
        docs = []
        for item in yaml.safe_load_all(content):
            if isinstance(item, dict):
                docs.append(item)
        return docs
    except Exception:
        return []


def parse_json(content: str) -> dict:
    try:
        item = json.loads(content)
        if isinstance(item, dict):
            return item
        return {}
    except Exception:
        return {}

import json
import re

import yaml


def detect_module(content: str, filename: str | None) -> str:
    name = (filename or "").lower()
    text = content.lower()
    if name.endswith(".tf") or 'resource "aws_' in text or "terraform {" in text or "provider \"" in text:
        return "stacklint"
    if "dockerfile" in name or re.search(r"(?m)^from\s+\S+", text):
        return "dockyard"
    if "alert" in name or ("groups:" in text and ("alert:" in text or "expr:" in text)):
        return "signalbook"
    if "jenkinsfile" in name or ".github/workflows" in name or "github/workflows" in name:
        return "gatehouse"
    if "stages:" in text or ("jobs:" in text and "runs-on" in text) or ("on:" in text and "uses:" in text):
        return "gatehouse"
    if name.endswith("package.json") or name.endswith("requirements.txt") or name.endswith(".env"):
        return "tracepack"
    if "apiversion:" in text and "kind:" in text:
        return "podscope"
    if content.strip().startswith("{") and any(key in text for key in ['"security_groups"', '"securitygroups"', '"buckets"', '"identities"', '"cloudtrail"']):
        return "cloudposture"
    if "cloud" in name and (content.strip().startswith("{") or name.endswith((".json", ".yaml", ".yml"))):
        return "cloudposture"
    if "dependencies" in text or "api_key" in text or "=" in text:
        return "tracepack"
    return "tracepack"


def detect_input_type(content: str, filename: str | None) -> str:
    name = (filename or "").lower()
    if name.endswith(".tf"):
        return "terraform"
    if "dockerfile" in name or re.search(r"(?m)^from\s+\S+", content.lower()):
        return "dockerfile"
    if name.endswith(".env") or "/.env" in name:
        return "dotenv"
    if "groups:" in content and ("alert:" in content or "expr:" in content):
        return "prometheus-rules"
    if name.endswith(".json") or content.strip().startswith("{"):
        return "json"
    if name.endswith("requirements.txt"):
        return "requirements"
    if name.endswith((".yaml", ".yml")) or re.search(r"(?m)^\s*\w+:", content):
        return "yaml"
    return "text"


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

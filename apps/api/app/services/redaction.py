import re

def redact_value(value: str) -> str:
    if not value:
        return value
    clean = str(value)
    if len(clean) <= 8:
        return "[redacted]"
    return clean[:4] + "..." + clean[-4:]

def redact_line(line: str) -> str:
    patterns = [
        r"(?i)(password|passwd|token|secret|api_key|apikey|access_key|private_key|client_secret)(\s*[:=]\s*)([^\s\"']+)",
        r"(?i)(bearer\s+)([a-z0-9._\-]{12,})",
        r"(AKIA[0-9A-Z]{12,20})",
    ]
    output = line
    for pattern in patterns:
        output = re.sub(pattern, lambda m: m.group(1) + (m.group(2) if len(m.groups()) > 1 else "") + "[redacted]", output)
    return output

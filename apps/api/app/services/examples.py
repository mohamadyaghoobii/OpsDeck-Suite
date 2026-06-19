from pathlib import Path

from app.services.detection import detect_input_type, detect_module

EXAMPLE_ROOT = Path(__file__).resolve().parents[4] / "examples"

_PROFILE = "hardened"
_RISKY = "risky"


def _profile_for(name: str) -> str:
    lower = name.lower()
    if _PROFILE in lower or name.endswith(".example"):
        return "hardened"
    if _RISKY in lower:
        return "risky"
    return "sample"


def load_examples() -> list[dict]:
    examples: list[dict] = []
    if not EXAMPLE_ROOT.exists():
        return examples
    for path in sorted(EXAMPLE_ROOT.iterdir()):
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        examples.append({
            "name": path.name,
            "content": content,
            "size": path.stat().st_size,
            "module": detect_module(content, path.name),
            "input_type": detect_input_type(content, path.name),
            "profile": _profile_for(path.name),
        })
    return examples

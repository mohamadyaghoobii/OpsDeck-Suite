from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[4] / "examples"


def load_examples() -> list[dict]:
    examples = []
    if not EXAMPLE_ROOT.exists():
        return examples
    for path in sorted(EXAMPLE_ROOT.iterdir()):
        if path.is_file():
            examples.append({"name": path.name, "content": path.read_text(encoding="utf-8"), "size": path.stat().st_size})
    return examples

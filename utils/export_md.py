from pathlib import Path

def export_markdown(text: str, out_path: Path):
    out_path.write_text(text, encoding="utf-8")
    return out_path

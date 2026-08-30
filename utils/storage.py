from pathlib import Path
import json, time

def session_dir(base: Path) -> Path:
    ts = time.strftime("%Y%m%d-%H%M%S")
    d = base / ts
    d.mkdir(parents=True, exist_ok=True)
    return d

def write_jsonl(path: Path, records):
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

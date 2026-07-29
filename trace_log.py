import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def append_trace_entry(entry: dict[str, Any], log_path: str | Path | None = None) -> Path:
    target_path = Path(log_path or "run_log.json")
    target_path.parent.mkdir(parents=True, exist_ok=True)

    if target_path.exists():
        with target_path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    else:
        data = []

    payload = dict(entry)
    payload.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
    data.append(payload)

    with target_path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return target_path


def load_trace_log(log_path: str | Path | None = None) -> list[dict[str, Any]]:
    target_path = Path(log_path or "run_log.json")
    if not target_path.exists():
        return []
    with target_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)
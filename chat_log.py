"""Append local storefront chat and support handoff results as JSON Lines."""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CHAT_LOG_PATH = ROOT / "eval" / "manual_chat_results.jsonl"
_write_lock = threading.Lock()


def append_chat_record(record: dict[str, Any], path: Path = CHAT_LOG_PATH) -> None:
    """Append one local test conversation result without credential fields."""
    safe_record = {
        key: value for key, value in record.items()
        if key.lower() not in {"api_key", "llm_api_key", "authorization", "token"}
    }
    safe_record.setdefault("recorded_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    path.parent.mkdir(parents=True, exist_ok=True)
    with _write_lock, path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(safe_record, ensure_ascii=False) + "\n")

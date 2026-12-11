"""Append-only JSONL audit trail. Never stores raw topics or report text."""
import hashlib
import json
import threading
from datetime import datetime, timezone

import settings

_lock = threading.Lock()


def topic_fingerprint(topic: str) -> str:
    return hashlib.sha256((topic or "").encode("utf-8")).hexdigest()[:16]


def audit(event: str, **fields) -> None:
    record = {"ts": datetime.now(timezone.utc).isoformat(), "event": event, **fields}
    try:
        with _lock, open(settings.AUDIT_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass  # auditing must never break the request
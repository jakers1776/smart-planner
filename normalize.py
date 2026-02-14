from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from dateutil.parser import isoparse
from typing import Any, Optional

def clamp_priority(p: Any) -> int:
    try:
        p = int(p)
    except Exception:
        return 2
    return max(0, min(3, p))

def normalize_due_date(d: Any) -> Optional[str]:
    if d is None:
        return None
    if isinstance(d, str):
        s = d.strip()
        if s.lower() in {"", "null", "none"}:
            return None
        # Accept ISO dates only; if model returns something else, reject
        try:
            dt = isoparse(s).date()
            return dt.isoformat()
        except Exception:
            return None
    return None

def normalize_tags(tags: Any) -> list[str]:
    if not tags:
        return []
    if isinstance(tags, list):
        out = []
        for t in tags:
            if isinstance(t, str):
                tt = t.strip()
                if tt:
                    out.append(tt)
        return out[:10]
    if isinstance(tags, str):
        return [x.strip() for x in tags.split(",") if x.strip()][:10]
    return []

def normalize_llm_output(obj: dict[str, Any]) -> list[dict[str, Any]]:
    tasks = obj.get("tasks", [])
    if not isinstance(tasks, list):
        return []
    normalized = []
    for t in tasks:
        if not isinstance(t, dict):
            continue
        title = (t.get("title") or "").strip()
        if not title:
            continue
        normalized.append({
            "title": title,
            "notes": (t.get("notes") or "").strip(),
            "priority": clamp_priority(t.get("priority", 2)),
            "due_date": normalize_due_date(t.get("due_date")),
            "tags": normalize_tags(t.get("tags")),
        })
    return normalized

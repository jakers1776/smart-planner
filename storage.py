from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import date, datetime
from pathlib import Path
from typing import Any, Literal, Optional

Status = Literal["open", "done"]

@dataclass
class Task:
    id: int
    title: str
    notes: str = ""
    priority: int = 2  # 0..3
    due_date: Optional[str] = None  # ISO YYYY-MM-DD
    tags: list[str] = None
    status: Status = "open"
    created_at: str = ""
    updated_at: str = ""
    source_text: str = ""
    llm_raw: Any = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["tags"] = self.tags or []
        return d

class JsonStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text(json.dumps({"next_id": 1, "tasks": []}, indent=2), encoding="utf-8")

    def _read(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def list_tasks(self, *, include_done: bool = False) -> list[dict[str, Any]]:
        data = self._read()
        tasks = data.get("tasks", [])
        if include_done:
            return tasks
        return [t for t in tasks if t.get("status") != "done"]

    def get_task(self, task_id: int) -> Optional[dict[str, Any]]:
        data = self._read()
        for t in data.get("tasks", []):
            if t.get("id") == task_id:
                return t
        return None

    def add_tasks(self, tasks: list[Task]) -> list[Task]:
        data = self._read()
        next_id = int(data.get("next_id", 1))
        now = datetime.now().isoformat(timespec="seconds")

        stored = []
        for task in tasks:
            task.id = next_id
            next_id += 1
            task.created_at = now
            task.updated_at = now
            stored.append(task)

        data["next_id"] = next_id
        data.setdefault("tasks", [])
        data["tasks"].extend([t.to_dict() for t in stored])
        self._write(data)
        return stored

    def mark_done(self, task_id: int, done: bool = True) -> bool:
        data = self._read()
        now = datetime.now().isoformat(timespec="seconds")
        changed = False
        for t in data.get("tasks", []):
            if t.get("id") == task_id:
                t["status"] = "done" if done else "open"
                t["updated_at"] = now
                changed = True
                break
        if changed:
            self._write(data)
        return changed

    def update_task_from_text(self, task_id: int, fields: dict[str, Any]) -> bool:
        data = self._read()
        now = datetime.now().isoformat(timespec="seconds")
        changed = False
        for t in data.get("tasks", []):
            if t.get("id") == task_id:
                for k, v in fields.items():
                    if v is not None:
                        t[k] = v
                t["updated_at"] = now
                changed = True
                break
        if changed:
            self._write(data)
        return changed

from __future__ import annotations

import json
import requests
from typing import Any

OLLAMA_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """You are a task parsing assistant.
Return ONLY valid JSON. No prose. No markdown.
"""

def build_user_prompt(text: str, today_iso: str) -> str:
    return f"""
Today is {today_iso}.
Interpret the user's input into 1 or more tasks.

Priority scale (integer):
0 = urgent/critical (deadline imminent or serious consequence)
1 = important/soon
2 = normal
3 = low/nice-to-have

Output JSON schema:
{{
  "tasks": [
    {{
      "title": "short title",
      "notes": "optional details",
      "priority": 0,
      "due_date": "YYYY-MM-DD or null",
      "tags": ["optional","tags"]
    }}
  ]
}}

Rules:
- due_date must be an ISO date (YYYY-MM-DD) or null.
- priority must be 0..3.
- tags should be short single words where possible.
- If the input contains multiple actionable items, split them into separate tasks.

User input:
{text}
""".strip()

def ollama_parse_tasks(text: str, today_iso: str, model: str = "mistral") -> dict[str, Any]:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(text, today_iso)},
        ],
        "stream": False,
        # Helps some models behave: keep it low for determinism
        "options": {"temperature": 0.2},
    }

    r = requests.post(OLLAMA_URL, json=payload, timeout=60)
    r.raise_for_status()
    data = r.json()
    content = data["message"]["content"].strip()

    # First attempt
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # Retry once with a stricter correction instruction
        repair_payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": "Your last response was invalid JSON. Return ONLY valid JSON that matches the schema."},
                {"role": "user", "content": content},
            ],
            "stream": False,
            "options": {"temperature": 0.0},
        }
        rr = requests.post(OLLAMA_URL, json=repair_payload, timeout=60)
        rr.raise_for_status()
        repaired = rr.json()["message"]["content"].strip()
        return json.loads(repaired)

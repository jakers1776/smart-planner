# Plan CLI

A simple command-line planning app powered by **Python + Ollama (Mistral) + JSON storage**.

It converts natural language into structured tasks with priorities and due dates.

Example:

```bash
python plan.py add "Pay rent tomorrow, urgent. Also schedule dentist next week."
```

Outputs structured tasks like:

- Pay rent — P0 — 2026-02-14  
- Schedule dentist — P2 — 2026-02-20  

---

# Features

- Natural language task parsing via Ollama
- Priority system (P0–P3)
- ISO date handling (YYYY-MM-DD)
- JSON file storage (no database required)
- Rich CLI table output
- Edit + reparse tasks with LLM
- Safe JSON validation + retry logic

---

# Requirements

- Python 3.9+
- Ollama installed locally
- Mistral model pulled in Ollama

Install Ollama:

https://ollama.com

Pull mistral:

```bash
ollama pull mistral
```

Start Ollama (if not already running):

```bash
ollama serve
```

---

# Installation

Clone or create a folder and add the project files.

Install dependencies:

```bash
pip install -r requirements.txt
```

Project structure:

```
plan/
  plan.py
  storage.py
  llm.py
  normalize.py
  requirements.txt
  data/
    tasks.json
```

Create `data/tasks.json`:

```json
{
  "next_id": 1,
  "tasks": []
}
```

---

# Usage

## Add Tasks

```bash
python plan.py add "Finish report by Friday, urgent"
```

You can include multiple tasks:

```bash
python plan.py add "Pay rent tomorrow. Call accountant next week."
```

---

## List Tasks

Open tasks:

```bash
python plan.py list
```

All tasks (including done):

```bash
python plan.py list --all
```

---

## Mark Done

```bash
python plan.py done 3
```

Reopen:

```bash
python plan.py reopen 3
```

---

## Show Task Details

```bash
python plan.py show 2
```

---

## Edit (Re-parse With LLM)

```bash
python plan.py edit 2 "Actually this isn't urgent and due next month"
```

This re-runs the LLM parser and updates the task.

---

# Priority System

| Priority | Meaning |
|----------|----------|
| P0 | Urgent / critical / serious consequence |
| P1 | Important / soon |
| P2 | Normal |
| P3 | Low / nice-to-have |

The model assigns priority based on:
- Deadlines
- Words like “urgent”, “ASAP”
- Context clues

Priority is clamped to 0–3 for safety.

---

# Storage Format

Tasks are stored in:

```
data/tasks.json
```

Example:

```json
{
  "next_id": 3,
  "tasks": [
    {
      "id": 1,
      "title": "Pay rent",
      "notes": "urgent",
      "priority": 0,
      "due_date": "2026-02-14",
      "tags": ["finance"],
      "status": "open",
      "created_at": "2026-02-13T12:00:00",
      "updated_at": "2026-02-13T12:00:00",
      "source_text": "Pay rent tomorrow, urgent",
      "llm_raw": { ... }
    }
  ]
}
```

---

# How It Works

1. User enters natural language.
2. App sends structured prompt to Ollama (Mistral).
3. Model returns JSON only.
4. App validates and normalizes:
   - Clamps priority
   - Validates ISO dates
   - Cleans tags
5. Tasks saved to JSON store.
6. Rich table renders in terminal.

---

# Model Configuration

Default model:

```python
model="mistral"
```

You can override:

```bash
python plan.py add "Task text" --model mistral
```

Ollama endpoint defaults to:

```
http://localhost:11434/api/chat
```

You can modify this in `llm.py`.

---

# Reliability Safeguards

- JSON-only system prompt
- Automatic retry if invalid JSON
- Strict schema validation
- Priority clamping
- Date normalization

If parsing fails, no task is saved.

---

# Future Improvements

Recommended next upgrades:

- `--today` and `--week` filters
- Recurring tasks
- Interactive triage mode
- Deterministic rule overrides for deadlines
- Config file support
- Search command
- Fuzzy matching
- Natural language reprioritization

---

# Example Workflow

Morning planning:

```bash
python plan.py add "File taxes by April 15. Email Bob this week. Research vacation ideas."
python plan.py list
```

During day:

```bash
python plan.py done 1
python plan.py list
```

Adjust priority:

```bash
python plan.py edit 2 "Email Bob tomorrow morning, urgent"
```

---

# Philosophy

This is intentionally:

- Local-first
- No cloud dependencies
- No external APIs
- Fully inspectable storage
- LLM-assisted but deterministic where it matters

---

# License

Use it, modify it, improve it.

---

If you'd like, I can also generate:

- A version with SQLite instead of JSON
- A packaged `pip install` CLI
- A Makefile
- A config system
- A Docker version
- A TUI version (like taskwarrior but LLM-powered)

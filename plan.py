from __future__ import annotations

from datetime import date
from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table

from storage import JsonStore, Task
from llm import ollama_parse_tasks
from normalize import normalize_llm_output

app = typer.Typer(no_args_is_help=True)
console = Console()

STORE_PATH = Path("data/tasks.json")

def render_tasks(tasks: list[dict], title: str = "Tasks") -> None:
    table = Table(title=title)
    table.add_column("ID", justify="right")
    table.add_column("P")
    table.add_column("Due")
    table.add_column("Status")
    table.add_column("Title", overflow="fold")
    table.add_column("Tags", overflow="fold")

    for t in tasks:
        table.add_row(
            str(t.get("id")),
            f"P{t.get('priority', 2)}",
            str(t.get("due_date") or ""),
            str(t.get("status") or ""),
            t.get("title") or "",
            ", ".join(t.get("tags") or []),
        )
    console.print(table)

@app.command()
def add(text: str, model: str = "mistral"):
    """
    Add task(s) from natural language.
    """
    store = JsonStore(STORE_PATH)
    today_iso = date.today().isoformat()

    parsed = ollama_parse_tasks(text=text, today_iso=today_iso, model=model)
    normalized = normalize_llm_output(parsed)

    if not normalized:
        console.print("[red]No tasks parsed. Try rephrasing.[/red]")
        raise typer.Exit(code=1)

    tasks = []
    for t in normalized:
        tasks.append(
            Task(
                id=0,
                title=t["title"],
                notes=t["notes"],
                priority=t["priority"],
                due_date=t["due_date"],
                tags=t["tags"],
                status="open",
                source_text=text,
                llm_raw=parsed,
            )
        )

    stored = store.add_tasks(tasks)
    console.print(f"[green]Added {len(stored)} task(s).[/green]")
    render_tasks([s.to_dict() for s in stored], title="Added")

@app.command()
def list(all: bool = False):
    """
    List tasks.
    """
    store = JsonStore(STORE_PATH)
    tasks = store.list_tasks(include_done=all)
    # Sort: open first, then priority, then due date
    def sort_key(t: dict):
        status = 1 if t.get("status") == "done" else 0
        pr = int(t.get("priority", 2))
        due = t.get("due_date") or "9999-12-31"
        return (status, pr, due, t.get("id", 0))
    tasks = sorted(tasks, key=sort_key)
    render_tasks(tasks, title="All Tasks" if all else "Open Tasks")

@app.command()
def done(task_id: int):
    """
    Mark a task as done.
    """
    store = JsonStore(STORE_PATH)
    ok = store.mark_done(task_id, True)
    if not ok:
        console.print("[red]Task not found.[/red]")
        raise typer.Exit(code=1)
    console.print(f"[green]Marked {task_id} done.[/green]")

@app.command()
def reopen(task_id: int):
    """
    Reopen a completed task.
    """
    store = JsonStore(STORE_PATH)
    ok = store.mark_done(task_id, False)
    if not ok:
        console.print("[red]Task not found.[/red]")
        raise typer.Exit(code=1)
    console.print(f"[green]Reopened {task_id}.[/green]")

@app.command()
def show(task_id: int):
    """
    Show a task with details.
    """
    store = JsonStore(STORE_PATH)
    t = store.get_task(task_id)
    if not t:
        console.print("[red]Task not found.[/red]")
        raise typer.Exit(code=1)
    console.print(f"[bold]#{t['id']}[/bold] {t.get('title','')}")
    console.print(f"Priority: P{t.get('priority',2)}")
    console.print(f"Due: {t.get('due_date') or ''}")
    console.print(f"Status: {t.get('status')}")
    if t.get("tags"):
        console.print(f"Tags: {', '.join(t.get('tags'))}")
    if t.get("notes"):
        console.print("\nNotes:")
        console.print(t["notes"])

@app.command()
def edit(task_id: int, text: str, model: str = "mistral"):
    """
    Re-parse a task from new text and overwrite its fields.
    """
    store = JsonStore(STORE_PATH)
    today_iso = date.today().isoformat()

    parsed = ollama_parse_tasks(text=text, today_iso=today_iso, model=model)
    normalized = normalize_llm_output(parsed)
    if not normalized:
        console.print("[red]No task parsed from edit text.[/red]")
        raise typer.Exit(code=1)

    # Use the first parsed task as the update
    t = normalized[0]
    ok = store.update_task_from_text(task_id, {
        "title": t["title"],
        "notes": t["notes"],
        "priority": t["priority"],
        "due_date": t["due_date"],
        "tags": t["tags"],
        "source_text": text,
        "llm_raw": parsed,
    })
    if not ok:
        console.print("[red]Task not found.[/red]")
        raise typer.Exit(code=1)

    console.print(f"[green]Updated {task_id}.[/green]")
    show(task_id)

if __name__ == "__main__":
    app()

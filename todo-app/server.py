"""
To-do manager MCP server (mcp 2.x style).

What this teaches:
  - Tools     : actions Claude can call (add, list, complete, delete)
  - Resource  : data Claude can read (todo://tasks)
  - Prompt    : a reusable template (daily_review)
  - State     : tasks are saved in tasks.json, so they survive restarts
  - Errors    : tools return clear messages instead of crashing
"""

import json
import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer  # v2 name (v1 called it FastMCP)

mcp = MCPServer("todo-manager")

# tasks.json is created next to this script the first time you add a task.
DATA_FILE = Path(__file__).parent / "tasks.json"


# ---------------------------------------------------------------------------
# Storage helpers (plain Python, not exposed to Claude)
# ---------------------------------------------------------------------------

def load_data() -> dict:
    """Read tasks from disk. Return an empty list if the file doesn't exist."""
    if not DATA_FILE.exists():
        return {"next_id": 1, "tasks": []}
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_data(data: dict) -> None:
    """Write tasks to disk."""
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def format_task(task: dict) -> str:
    """Turn one task into a readable line, like: [x] 3. Buy milk"""
    mark = "x" if task["done"] else " "
    return f"[{mark}] {task['id']}. {task['title']}"


# ---------------------------------------------------------------------------
# Tools: Claude decides when to call these by reading the name + docstring.
# structured_output=False sends plain text only, which keeps the Inspector
# from showing schema validation warnings while you learn.
# ---------------------------------------------------------------------------

@mcp.tool(structured_output=False)
def add_task(title: str) -> str:
    """Add a new task to the to-do list. Use this when the user wants to remember or plan something."""
    title = title.strip()
    if not title:
        return "Error: the task title cannot be empty."

    data = load_data()
    task = {"id": data["next_id"], "title": title, "done": False}
    data["tasks"].append(task)
    data["next_id"] += 1
    save_data(data)
    return f"Added: {format_task(task)}"


@mcp.tool(structured_output=False)
def list_tasks(show_done: bool = True) -> str:
    """List all tasks. Set show_done to false to see only tasks that are not finished."""
    data = load_data()
    tasks = data["tasks"]
    if not show_done:
        tasks = [t for t in tasks if not t["done"]]

    if not tasks:
        return "No tasks found."
    return "\n".join(format_task(t) for t in tasks)


@mcp.tool(structured_output=False)
def complete_task(task_id: int) -> str:
    """Mark a task as done, using its numeric id from list_tasks."""
    data = load_data()
    for task in data["tasks"]:
        if task["id"] == task_id:
            task["done"] = True
            save_data(data)
            return f"Completed: {format_task(task)}"
    return f"Error: no task with id {task_id}. Use list_tasks to see valid ids."


@mcp.tool(structured_output=False)
def delete_task(task_id: int) -> str:
    """Permanently delete a task, using its numeric id from list_tasks."""
    data = load_data()
    remaining = [t for t in data["tasks"] if t["id"] != task_id]
    if len(remaining) == len(data["tasks"]):
        return f"Error: no task with id {task_id}. Use list_tasks to see valid ids."

    data["tasks"] = remaining
    save_data(data)
    return f"Deleted task {task_id}."


# ---------------------------------------------------------------------------
# Resource: data that can be read (the app or user attaches it as context).
# ---------------------------------------------------------------------------

@mcp.resource("todo://tasks")
def all_tasks_resource() -> str:
    """The full to-do list as plain text."""
    tasks = load_data()["tasks"]
    if not tasks:
        return "The to-do list is empty."
    return "\n".join(format_task(t) for t in tasks)


# ---------------------------------------------------------------------------
# Prompt: a reusable template the user can pick, filled in with a parameter.
# ---------------------------------------------------------------------------

@mcp.prompt()
def daily_review(focus: str = "the most important work") -> str:
    """Ask Claude to review the to-do list and plan the day."""
    return (
        "Use the list_tasks tool to read my current tasks. "
        f"Then suggest a short plan for today, focusing on {focus}. "
        "Point out anything that looks overdue or unclear."
    )


if __name__ == "__main__":
    # IMPORTANT: with stdio, stdout is the protocol channel.
    # Never use print() for debugging. Write to stderr instead:
    print("todo-manager starting...", file=sys.stderr)
    mcp.run()
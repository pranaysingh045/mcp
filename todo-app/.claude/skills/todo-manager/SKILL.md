---
name: todo-manager
description: Use the Todo Manager MCP server to add, review, complete, or delete tasks, and explain how the Skill relates to MCP tools, resources, and prompts.
---

# Todo Manager Skill

Use this skill when the user asks to manage their to-do list or wants to learn how this Todo Manager MCP example works.

## MCP learning map

An MCP server exposes capabilities to a client such as Claude. In this project, `server.py` registers:

- **Tools** — actions Claude can call: `add_task`, `list_tasks`, `complete_task`, and `delete_task`.
- **Resource** — readable context at `todo://tasks`, containing the full list.
- **Prompt** — a reusable template named `daily_review` that asks for a plan based on the tasks.
- **Local state** — `tasks.json` stores tasks and the next ID, so they persist between server runs.

A **Skill is not an MCP primitive**. This `SKILL.md` gives the assistant reusable instructions for using the MCP server well. The server provides the actual tools, resource, and prompt; the Skill tells the assistant when and how to use them.

## Task workflow

1. Use `list_tasks` when the user asks to see, review, or choose from their tasks. Set `show_done` to `false` when they ask for open or unfinished tasks only.
2. Use `add_task` when the user asks to remember, plan, or add a task. Keep the title faithful to the user's wording; do not invent deadlines or details.
3. Use `complete_task` only when the user clearly says a task is finished. Use the numeric ID returned by `list_tasks` or a prior tool result.
4. `delete_task` permanently removes a task. Confirm which task the user wants deleted before calling it if their request is ambiguous; use its numeric ID.
5. For a day-planning request, use the `daily_review` prompt if the client supports MCP prompts. It instructs the assistant to read tasks and propose a short plan.
6. Use the `todo://tasks` resource when the user specifically asks for the complete list as context and their MCP client can read resources.
7. Report the result of each action plainly. If a tool returns an error, explain it and do not claim the task changed.

## Examples

- “Add buy groceries” → call `add_task` with `title="buy groceries"`.
- “What do I still need to do?” → call `list_tasks` with `show_done=false`.
- “Mark task 3 complete” → call `complete_task` with `task_id=3`.
- “Delete the old task” → first list tasks if needed, identify the exact task, and confirm if it is unclear; then call `delete_task` with its ID.
- “Help me plan today” → use `daily_review` when available, then produce a concise plan based on the actual task list.

## Important constraints

- Do not claim to have called an MCP tool if the MCP server is unavailable or the client does not expose it.
- Do not modify `tasks.json` directly as a substitute for MCP tools during normal task operations.
- Do not expose unrelated tasks or data when answering a focused question.

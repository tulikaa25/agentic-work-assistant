import json
from datetime import date

from db import run
from memory import remember_fact
from rag import search_docs


def create_task(title, due=""):
    if due:
        date.fromisoformat(due)  # raises an error unless it is YYYY-MM-DD
    run("INSERT INTO tasks VALUES (?, ?, ?)", (title, due, "pending"))
    return "Task created successfully: " + title


def list_tasks():
    rows = run("SELECT title, due, status FROM tasks")
    return json.dumps([dict(row) for row in rows])


def complete_task(title):
    rows = run(
        "UPDATE tasks SET status = 'done' WHERE lower(title) = lower(?) RETURNING title",
        (title,),
    )
    if not rows:
        return "No task found with the title: " + title
    return "Task marked as done: " + title


FUNCTIONS = {
    "create_task": create_task,
    "list_tasks": list_tasks,
    "complete_task": complete_task,
    "remember_fact": remember_fact,
    "search_docs": search_docs,
}

# Standard format: Gemini tool declarations (JSON Schema)
DECLARATIONS = [
    {
        "type": "function",
        "name": "create_task",
        "description": "Create a new task for the user.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "The title of the task",
                },
                "due": {
                    "type": "string",
                    "description": "The due date of the task in YYYY-MM-DD format",
                },
            },
            "required": ["title"],
        },
    },
    {
        "type": "function",
        "name": "list_tasks",
        "description": "Show all saved tasks",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "type": "function",
        "name": "complete_task",
        "description": "Mark a saved task as done. If unsure of the exact title, call list_tasks first.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "The exact title of the saved task",
                },
            },
            "required": ["title"],
        },
    },
    {
        "type": "function",
        "name": "remember_fact",
        "description": (
            "Save a lasting fact about the user. Use it when the user asks you to remember "
            "something, or shares a lasting preference or project detail. "
            "Do not save questions, small talk, secrets, or tasks and their progress "
            "(use create_task and complete_task for those). "
            "If the new fact changes or contradicts a saved one, pass its id as replaces_id."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "fact": {
                    "type": "string",
                    "description": "One short sentence that makes sense on its own",
                },
                "kind": {
                    "type": "string",
                    "enum": ["preference", "fact"],
                    "description": "preference: how the user wants you to work. fact: anything else",
                },
                "replaces_id": {
                    "type": "integer",
                    "description": "Id of the saved memory that this one replaces",
                },
            },
            "required": ["fact", "kind"],
        },
    },
    {
        "type": "function",
        "name": "search_docs",
        "description": "Search the user's project documentation, such as deployment instructions.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Words to search for",
                },
            },
            "required": ["query"],
        },
    },
]

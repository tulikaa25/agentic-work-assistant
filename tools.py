import json

from db import run


def create_task(title, due=""):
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
]

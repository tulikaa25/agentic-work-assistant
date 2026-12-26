import json

from db import run


def create_task(title, due=""):
    run("INSERT INTO tasks VALUES (?, ?, ?)", (title, due, "pending"))
    return "Task created successfully: " + title


def list_tasks():
    rows = run("SELECT title, due, status FROM tasks")
    return json.dumps([dict(row) for row in rows])


FUNCTIONS = {"create_task": create_task, "list_tasks": list_tasks}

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
]

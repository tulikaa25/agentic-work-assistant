import json

tasks = []


def create_task(title, due=""):
    tasks.append({"title": title, "due": due, "status": "pending"})
    return "Task created successfully: " + title


def list_tasks():
    return json.dumps(tasks)


# Our own lookup: tool name -> real Python function
FUNCTIONS = {"create_task": create_task, "list_tasks": list_tasks}

# Standard format: Gemini Interactions API tool declarations.
# "parameters" follows JSON Schema. Names and descriptions are our choice.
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

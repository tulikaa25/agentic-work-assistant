"""LangChain versions of the tools. The real work stays in tools.py, so main.py is unchanged."""

from langchain_core.tools import tool
from langgraph.types import interrupt
from datetime import date

import tools


@tool(parse_docstring=True)
def create_task(title: str, due: str = "") -> str:
    """Create a new task for the user.

    Args:
        title: The title of the task
        due: The due date of the task in YYYY-MM-DD format
    """
    return tools.create_task(title, due)


@tool
def list_tasks() -> str:
    """Show all saved tasks."""
    return tools.list_tasks()


@tool(parse_docstring=True)
def complete_task(title: str) -> str:
    """Mark a saved task as done. If unsure of the exact title, call list_tasks first.

    Args:
        title: The exact title of the saved task
    """

    answer=interrupt(f"Mark '{title}' as complete? (yes/no)")
    if(answer!="yes"):
        return f"User declined.Nothing as changed for the task"
    return tools.complete_task(title)


@tool(parse_docstring=True)
def update_task(title: str, due: str) -> str:
    """Set or change the due date of an existing pending task. Use this, not create_task, when the task already exists. If unsure of the exact title, call list_tasks first.

    Args:
        title: The exact title of the saved task
        due: The new due date as YYYY-MM-DD
    """
    date.fromisoformat(due)  # reject a bad date before asking the user
    answer = interrupt(f"Change the due date of '{title}' to {due}? (yes/no)")
    if answer != "yes":
        return "The user declined. The due date was not changed."
    return tools.update_task(title, due)


@tool(parse_docstring=True)
def remember_preference(preference: str, replaces_id: int | None = None) -> str:
    """Save how the user wants you to work, such as answer style or language. Do not save facts about projects, tasks, progress or secrets. If it changes a saved preference, pass that id as replaces_id.

    Args:
        preference: One short sentence that makes sense on its own
        replaces_id: Id of the saved preference that this one replaces
    """
    return tools.remember_preference(preference, replaces_id)


@tool(parse_docstring=True)
def search_docs(query: str) -> str:
    """Search the user's project documentation, such as deployment instructions.

    Args:
        query: Words to search for
    """
    return tools.search_docs(query)


TOOLS = [create_task, list_tasks, complete_task, update_task, remember_preference, search_docs]

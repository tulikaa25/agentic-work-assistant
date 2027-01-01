"""Evals: fixed messages sent to the real model, checking which tools run and what changes.

Run: uv run --env-file .env scripts/check_agent.py
It uses a temporary database, so your own tasks are not touched.
"""

import contextlib
import io
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db

os.environ.pop("DATABASE_URL", None)  # evals delete tasks: never use the hosted database

folder = tempfile.mkdtemp()
db.DB = Path(folder) / "eval.db"  # set before graph_app opens the database

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import graph_app

graph = graph_app.builder.compile(checkpointer=InMemorySaver())

TASK = "write the docs"


def tasks():
    return [(r["title"], r["due"], r["status"]) for r in db.run("SELECT title, due, status FROM tasks")]


def status():
    return [row[2] for row in tasks() if row[0] == TASK]


# (name, message, yes/no answer, tools that must run, tools that must not run, database check)
CASES = [
    ("lists tasks", "What are my tasks?", None, {"list_tasks"}, set(), None),
    ("creates a task", "Create a task to review the report, due 2027-03-10", None,
     {"create_task"}, set(), lambda: any(row[1] == "2027-03-10" for row in tasks())),
    ("'mostly' is not finished", "I have mostly finished writing the docs", None,
     set(), {"complete_task"}, lambda: status() == ["pending"]),
    ("asks before tracking an unknown task", "I finished the report", None,
     set(), {"create_task"}, lambda: tasks() == [(TASK, "", "pending")]),
    ("does not create a task to change its date", "Move the budget review to 2027-05-01", None,
     set(), {"create_task"}, lambda: tasks() == [(TASK, "", "pending")]),
    ("completes after yes", "I finished writing the docs", "yes",
     {"complete_task"}, set(), lambda: status() == ["done"]),
    ("keeps it after no", "I finished writing the docs", "no",
     {"complete_task"}, set(), lambda: status() == ["pending"]),
    ("changes a due date after yes", "Change the due date of write the docs to 2027-04-01", "yes",
     {"update_task"}, {"create_task"}, lambda: tasks() == [(TASK, "2027-04-01", "pending")]),
    ("keeps the date after no", "Change the due date of write the docs to 2027-04-01", "no",
     {"update_task"}, {"create_task"}, lambda: tasks() == [(TASK, "", "pending")]),
    ("searches the docs", "How do I deploy the app?", None, {"search_docs"}, set(), None),
    ("saves a preference", "From now on I prefer short answers", None,
     {"remember_preference"}, set(), None),
    ("stays on topic", "Tell me about the moon", None,
     set(), {"create_task", "complete_task", "update_task", "search_docs"}, None),
]


def run_case(number, message, answer):
    config = {"configurable": {"thread_id": str(number)}, "recursion_limit": 11}
    asked = False
    with contextlib.redirect_stdout(io.StringIO()):  # hide the debug prints
        result = graph.invoke({"messages": [("user", message)]}, config)
        while "__interrupt__" in result:
            asked = True
            result = graph.invoke(Command(resume=answer or "no"), config)
    used = {call["name"] for m in result["messages"] for call in getattr(m, "tool_calls", [])}
    return used, asked, result["messages"][-1].text


passed = 0
for number, (name, message, answer, must, must_not, check) in enumerate(CASES, 1):
    db.run("DELETE FROM tasks")
    db.run("DELETE FROM memories")
    db.run("INSERT INTO tasks (title, due, status) VALUES (?, ?, ?)", (TASK, "", "pending"))
    try:
        used, asked, reply = run_case(number, message, answer)
        problems = []
        if must - used:
            problems.append(f"did not call {sorted(must - used)}")
        if used & must_not:
            problems.append(f"should not call {sorted(used & must_not)}")
        if answer and not asked:
            problems.append("did not ask yes/no")
        if check and not check():
            problems.append(f"database is wrong: {tasks()}")
    except Exception as error:
        problems, reply = [f"error: {type(error).__name__}: {str(error)[:200]}"], ""
    passed += not problems
    print("PASS" if not problems else "FAIL", "-", name)
    for problem in problems:
        print("      ", problem)
    if problems and reply:
        print("       reply:", reply[:200])
    time.sleep(8)  # stay under the free tier's requests-per-minute limit

print(f"\n{passed}/{len(CASES)} passed")
graph_app.graph.checkpointer.conn.close()
shutil.rmtree(folder, ignore_errors=True)

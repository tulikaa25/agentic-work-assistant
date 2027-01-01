"""The chat list and the messages shown on screen.

The checkpointer keeps what the model needs; these tables keep what the user sees.
"""

from db import run

def save_message(thread_id, role, text):
    # The first message creates the conversation and becomes its title
    run("INSERT INTO conversations (thread_id, title) VALUES (?, ?) ON CONFLICT (thread_id) DO NOTHING", (thread_id, text[:40]))
    run("INSERT INTO messages (thread_id, role, text) VALUES (?, ?, ?)", (thread_id, role, text))


def list_conversations():
    return run("SELECT thread_id, title FROM conversations ORDER BY rowid DESC")


def get_messages(thread_id):
    return run("SELECT role, text FROM messages WHERE thread_id = ? ORDER BY id", (thread_id,))

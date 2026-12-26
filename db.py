import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("assistant.db")


def run(sql, values=()):
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row
    with connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS tasks (title TEXT, due TEXT, status TEXT)"
        )
        connection.execute("CREATE TABLE IF NOT EXISTS memories (fact TEXT)")
        # Add the "kind" column to older databases, keeping the saved facts
        columns = [row["name"] for row in connection.execute("PRAGMA table_info(memories)")]
        if "kind" not in columns:
            connection.execute("ALTER TABLE memories ADD COLUMN kind TEXT DEFAULT 'fact'")
        connection.execute(
            "CREATE TABLE IF NOT EXISTS embeddings "
            "(model TEXT, text TEXT, vector TEXT, PRIMARY KEY (model, text))"
        )
        rows =connection.execute(sql, values).fetchall()
    connection.close()
    return rows

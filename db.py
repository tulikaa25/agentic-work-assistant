"""The database. Uses the hosted Postgres in DATABASE_URL if set, otherwise the local assistant.db."""

import os
import sqlite3
from functools import cache
from pathlib import Path

DB = Path(__file__).with_name("assistant.db")

CHAT_TABLES = (
    "CREATE TABLE IF NOT EXISTS conversations "
    "(thread_id TEXT PRIMARY KEY, title TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)",
    "CREATE TABLE IF NOT EXISTS messages "
    "(id INTEGER PRIMARY KEY, thread_id TEXT, role TEXT, text TEXT, "
    "created_at TEXT DEFAULT CURRENT_TIMESTAMP)",
)
EMBEDDINGS_TABLE = (
    "CREATE TABLE IF NOT EXISTS embeddings "
    "(model TEXT, text TEXT, vector TEXT, PRIMARY KEY (model, text))"
)


def run(sql, values=()):
    if os.environ.get("DATABASE_URL"):
        return run_postgres(sql, values)
    return run_sqlite(sql, values)


def run_sqlite(sql, values):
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
        for statement in (EMBEDDINGS_TABLE, *CHAT_TABLES):
            connection.execute(statement)
        rows = connection.execute(sql, values).fetchall()
    connection.close()
    return rows


@cache  # one shared set of connections, made on first use
def postgres_pool():
    from psycopg.rows import dict_row
    from psycopg_pool import ConnectionPool

    pool = ConnectionPool(
        os.environ["DATABASE_URL"],
        # these settings are the ones LangGraph's PostgresSaver needs
        kwargs={"autocommit": True, "row_factory": dict_row, "prepare_threshold": 0},
        check=ConnectionPool.check_connection,  # replace connections the server dropped
        open=True,
    )
    with pool.connection() as connection:
        # Postgres has no built-in rowid, so the tables that are read by rowid declare one
        for statement in (
            "CREATE TABLE IF NOT EXISTS tasks (title TEXT, due TEXT, status TEXT)",
            "CREATE TABLE IF NOT EXISTS memories (rowid SERIAL, fact TEXT, kind TEXT DEFAULT 'fact')",
            EMBEDDINGS_TABLE,
            CHAT_TABLES[0].replace("(thread_id", "(rowid SERIAL, thread_id"),
            CHAT_TABLES[1].replace("id INTEGER PRIMARY KEY", "id SERIAL PRIMARY KEY"),
        ):
            connection.execute(statement)
    return pool


def run_postgres(sql, values):
    with postgres_pool().connection() as connection:
        cursor = connection.execute(sql.replace("?", "%s"), values)  # Postgres writes ? as %s
        return cursor.fetchall() if cursor.description else []


def make_checkpointer():
    """Where LangGraph saves the state: the same database as everything else."""
    if os.environ.get("DATABASE_URL"):
        from langgraph.checkpoint.postgres import PostgresSaver

        saver = PostgresSaver(postgres_pool())
        saver.setup()  # creates LangGraph's tables the first time
        return saver
    from langgraph.checkpoint.sqlite import SqliteSaver

    return SqliteSaver(sqlite3.connect(DB, check_same_thread=False))

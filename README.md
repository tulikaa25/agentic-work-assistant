# agentic-work-assistant

A personal work assistant that tracks tasks, remembers preferences and answers from project documents. There are two versions: a plain Python one and a LangGraph one.

## Plain Python version

```mermaid
flowchart TD
    user([You type a message]) --> compact

    subgraph main["main.py"]
        compact["compact()<br/>over 6 turns: summarise old ones, keep 3"]
        request["Build the request<br/>system instruction: rules, date, preferences<br/>input: summary + history + message<br/>tools: declarations"]
        model["Gemini model"]
        run["run_tool()"]

        compact --> request --> model
        model -- function_call --> run
        run -- function_result --> model
    end

    model -- no tool call --> reply([Reply])

    run --> tasks["Task tools<br/>create, list, update, complete"]
    run --> remember["remember_preference"]
    run --> search["search_docs (rag.py)<br/>keyword + embedding search"]

    tasks --> db[("assistant.db<br/>tasks, memories, embeddings")]
    remember --> db
    search --> db
    search --> docs[/"docs/*.md"/]
    db -. preferences .-> request
```

The model and tool loop runs for at most 5 rounds per message.

| Kind of information | Where it is kept | Survives quit |
|---|---|---|
| Conversation | `history` and `summary`, in memory | No |
| Preferences | `memories` table | Yes |
| Tasks | `tasks` table | Yes |
| Project knowledge | `docs/` | Yes |

## LangGraph version

```mermaid
flowchart TD
    start([Message]) --> summarize["summarize<br/>over 7 turns: summarise old ones"]
    summarize --> model["model<br/>rules, date, preferences, summary, messages"]
    model -- tool call --> tools["tools<br/>complete_task asks yes/no first"]
    tools --> model
    model -- no tool call --> done([Reply])
```

| Part | How it works |
|---|---|
| Conversation state | saved by a LangGraph checkpointer in the database, one `thread_id` per chat |
| Chat list and messages on screen | `conversations` and `messages` tables (`chats.py`) |
| Confirmation | `interrupt` pauses before a task is completed or its due date changed |
| Cut-off runs | finished when the chat is opened again |
| Limits and errors | model retries; at most 11 graph steps per message |

## Run

Create a `.env` file with `GEMINI_API_KEY` and `GEMINI_MODEL`, then:

```
uv sync
uv run --env-file .env streamlit run app.py    # web page
uv run --env-file .env python graph_app.py     # LangGraph in the terminal
uv run --env-file .env main.py                 # plain Python version
```

Type `quit` to stop a terminal chat.

## Database

Without any setting, data is kept in `assistant.db`. To use a hosted Postgres instead, add `DATABASE_URL` to `.env` (or to the deployment's secrets). Tables are created automatically.

## Evals

```
uv run --env-file .env scripts/check_agent.py  # which tools run, using a temporary database
uv run --env-file .env scripts/check_rag.py    # document search
```



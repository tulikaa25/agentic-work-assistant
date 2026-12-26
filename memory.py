from db import run
from rag import cosine_similarity, document_vectors, embed

MIN_SCORE = 0.66  # tuned with scripts/check_memory.py
TOP_K = 3


def remember_fact(fact, kind="fact", replaces_id=None):
    if replaces_id:
        rows = run(
            "UPDATE memories SET fact = ?, kind = ? WHERE rowid = ? RETURNING rowid",
            (fact, kind, int(replaces_id)),
        )
        if rows:
            return "Memory updated: " + fact

    if run("SELECT 1 FROM memories WHERE lower(fact) = lower(?)", (fact,)):
        return "Already remembered: " + fact

    run("INSERT INTO memories (fact, kind) VALUES (?, ?)", (fact, kind))
    return "Fact remembered: " + fact


def recall(queries):
    """All preferences, plus the facts most relevant to any of the queries."""
    rows = run("SELECT rowid AS id, fact, kind FROM memories")
    preferences = [row for row in rows if row["kind"] == "preference"]
    facts = [row for row in rows if row["kind"] != "preference"]

    if facts:
        try:
            vectors = document_vectors([row["fact"] for row in facts])
            query_vectors = embed(queries, "RETRIEVAL_QUERY")
            scored = [
                (max(cosine_similarity(q, vector) for q in query_vectors), row)
                for row, vector in zip(facts, vectors)
            ]
            scored.sort(key=lambda item: item[0], reverse=True)
            facts = [row for score, row in scored if score >= MIN_SCORE][:TOP_K]
        except Exception as error:
            print("    could not search memories, sending all of them:", error)

    return [f"[{row['id']}] {row['fact']}" for row in preferences + facts]

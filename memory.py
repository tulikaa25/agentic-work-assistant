from db import run


def remember_preference(preference, replaces_id=None):
    if replaces_id:
        rows = run(
            "UPDATE memories SET fact = ? WHERE rowid = ? AND kind = 'preference' RETURNING rowid",
            (preference, int(replaces_id)),
        )
        if rows:
            return "Preference updated: " + preference

    if run("SELECT 1 FROM memories WHERE kind = 'preference' AND lower(fact) = lower(?)", (preference,)):
        return "Already remembered: " + preference

    run("INSERT INTO memories (fact, kind) VALUES (?, 'preference')", (preference,))
    return "Preference remembered: " + preference


def get_preferences():
    rows = run("SELECT rowid AS id, fact FROM memories WHERE kind = 'preference'")
    return [f"[{row['id']}] {row['fact']}" for row in rows]

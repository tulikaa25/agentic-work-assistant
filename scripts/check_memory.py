"""Test which saved facts are retrieved for a message. Uses a temporary database.

Run: uv run --env-file .env scripts/check_memory.py
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db
import memory

db.DB = Path(tempfile.mkdtemp()) / "test.db"

PREFERENCE = "The user prefers short answers."
FACTS = [
    "The user will use Docker for deployment.",
    "The backend stores its data in SQLite.",
    "Ravi reviews the user's pull requests.",
    "The user's frontend is written in React.",
]

# (message, fact that should be retrieved; None means no fact)
CASES = [
    ("how do I ship the app?", FACTS[0]),
    ("is my docker deployment done?", FACTS[0]),
    ("which database are we using?", FACTS[1]),
    ("who should look at my code?", FACTS[2]),
    ("what is the UI built with?", FACTS[3]),
    ("what is a good pizza topping?", None),
    ("who won the football match?", None),
]

memory.remember_fact(PREFERENCE, "preference")
for fact in FACTS:
    memory.remember_fact(fact)

passed = 0
for message, expected in CASES:
    found = [line.split("] ", 1)[1] for line in memory.recall([message])]
    facts = [fact for fact in found if fact != PREFERENCE]
    ok = PREFERENCE in found and (not facts if expected is None else expected in facts)
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {message}  ->  {facts}")

    vectors = memory.document_vectors(FACTS)
    query = memory.embed([message], "RETRIEVAL_QUERY")[0]
    print("        scores:", [round(memory.cosine_similarity(query, v), 3) for v in vectors])

print(f"\n{passed}/{len(CASES)} passed")

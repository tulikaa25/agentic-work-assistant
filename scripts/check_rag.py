"""Test questions for document search.

Run: uv run --env-file .env scripts/check_rag.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import rag

# (question, text the right chunk must contain; None means nothing should be found)
CASES = [
    ("ship the app", "docker build"),
    ("undo a bad release", "previous image tag"),
    ("where do secrets go", "API_KEY"),
    ("API_KEY", "API_KEY"),
    ("why am I getting status 429", "60 requests per minute"),
    ("my token stopped working", "expire after 24 hours"),
    ("port is already allocated", "8001:8000"),
    ("what happens after merging", "Delete the branch"),
    ("how do I set up the project on my laptop", "uv sync"),
    ("best pizza topping", None),
    ("who won the football match", None),
    ("how to water a cactus", None),
]

passed = 0
for question, expected in CASES:
    top = rag.rank(question)  # one query embedding per case
    found = [r[4] for r in rag.relevant(top)]
    ok = not found if expected is None else any(expected in text for text in found)
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  semantic={max(r[1] for r in top):.3f}  "
          f"keyword={max(r[2] for r in top):.2f}  {question}")

print(f"\n{passed}/{len(CASES)} passed")

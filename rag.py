import json
import math
import re
from functools import cache
from pathlib import Path

from google import genai
from google.genai import types

from db import run

DOCS = Path(__file__).with_name("docs")
EMBED_MODEL = "gemini-embedding-001"

MAX_CHARS = 500  # longer sections are split
OVERLAP_LINES = 1  # lines repeated between neighbouring chunks
MIN_SEMANTIC = 0.60  # tuned with scripts/check_rag.py
MIN_KEYWORD = 0.50
TOP_K = 3
COMMON_WORDS = set(
    "a an and are be can do does for from how i if in is it my of on or our "
    "should the this to we what when where which why with you".split()
)


# ---------- chunking ----------

def split_long(body):
    chunks, current = [], []
    for line in body.splitlines():
        if current and len("\n".join(current + [line])) > MAX_CHARS:
            chunks.append("\n".join(current))
            current = current[-OVERLAP_LINES:]
        current.append(line)
    chunks.append("\n".join(current))
    return chunks


def chunk_file(path):
    title, heading, lines, sections = path.stem, "Introduction", [], []
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_code = not in_code
        match = None if in_code else re.match(r"(#+) (.*)", line)
        if not match:
            lines.append(line)
            continue
        sections.append((heading, "\n".join(lines).strip()))
        lines = []
        if len(match[1]) == 1:
            title, heading = match[2], "Introduction"
        else:
            heading = match[2]
    sections.append((heading, "\n".join(lines).strip()))

    # Each chunk carries its title and heading, so it makes sense on its own
    return [
        (path.name, f"{title} > {heading}\n{part}")
        for heading, body in sections
        if body
        for part in split_long(body)
    ]


def load_chunks():
    return [chunk for path in sorted(DOCS.rglob("*.md")) for chunk in chunk_file(path)]


# ---------- semantic search ----------

@cache
def get_client():
    return genai.Client()


def embed(texts, task_type):
    # Standard format: google-genai embed_content call (up to 100 texts at once)
    vectors = []
    for start in range(0, len(texts), 100):
        response = get_client().models.embed_content(
            model=EMBED_MODEL,
            contents=texts[start:start + 100],
            config=types.EmbedContentConfig(task_type=task_type),
        )
        vectors += [embedding.values for embedding in response.embeddings]
    return vectors


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


def document_vectors(texts):
    # Vector store: embed only the chunks that are not saved yet
    rows = run("SELECT text, vector FROM embeddings WHERE model = ?", (EMBED_MODEL,))
    saved = {row["text"]: json.loads(row["vector"]) for row in rows}

    missing = [text for text in texts if text not in saved]
    if missing:
        print("    embedding", len(missing), "new chunks")
        for text, vector in zip(missing, embed(missing, "RETRIEVAL_DOCUMENT")):
            run("INSERT INTO embeddings VALUES (?, ?, ?) ON CONFLICT (model, text) DO UPDATE SET vector = excluded.vector", (EMBED_MODEL, text, json.dumps(vector)))
            saved[text] = vector

    return [saved[text] for text in texts]


# ---------- keyword search ----------

def words(text):
    return set(re.findall(r"[a-z0-9_]+", text.lower())) - COMMON_WORDS


def keyword_scores(query, texts):
    # Share of the query words found in each chunk; rare words count more
    chunk_words = [words(text) for text in texts]
    weights = {
        word: math.log(1 + len(texts) / (1 + sum(word in found for found in chunk_words)))
        for word in words(query)
    }
    total = sum(weights.values()) or 1
    return [sum(w for word, w in weights.items() if word in found) / total for found in chunk_words]


# ---------- hybrid search ----------

def rank(query):
    """Return (score, semantic, keyword, file, text) for every chunk, best first."""
    chunks = load_chunks()
    if not chunks:
        return []
    texts = [text for name, text in chunks]
    vectors = document_vectors(texts)
    query_vector = embed([query], "RETRIEVAL_QUERY")[0]

    semantic = [cosine_similarity(query_vector, vector) for vector in vectors]
    keyword = keyword_scores(query, texts)

    # Reciprocal rank fusion (a standard way to merge two rankings)
    fused = [0.0] * len(chunks)
    for scores in (semantic, keyword):
        order = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)
        for position, i in enumerate(order, start=1):
            if scores[i] > 0:
                fused[i] += 1 / (60 + position)

    results = [(fused[i], semantic[i], keyword[i], *chunks[i]) for i in range(len(chunks))]
    return sorted(results, reverse=True)


def relevant(results):
    # Threshold: a chunk must be close in meaning or share enough words
    return [r for r in results if r[1] >= MIN_SEMANTIC or r[2] >= MIN_KEYWORD][:TOP_K]


def search_docs(query):
    best = relevant(rank(query))
    if not best:
        return "Nothing relevant found in the documents."
    return "\n\n".join(f"From {name}:\n{text}" for _, _, _, name, text in best)

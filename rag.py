"""Retrieval over the course notes in docs/ using Ollama embeddings + cosine similarity."""
import json
import hashlib
from pathlib import Path

import numpy as np
import ollama

from common import DOCS_DIR, OUT_DIR, EMBED_MODEL

INDEX_FILE = OUT_DIR / "index.json"


def chunk_docs() -> list[dict]:
    """Split every markdown file into chunks at '## ' headings, keeping the heading as context."""
    chunks = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        doc_title, section, buf = "", "", []

        def flush():
            text = "\n".join(buf).strip()
            if text:
                chunks.append({"source": path.name, "section": section or doc_title,
                               "text": f"{doc_title} > {section}\n{text}" if section else text})

        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                flush(); buf = []
                doc_title, section = line[2:].strip(), ""
            elif line.startswith("## "):
                flush(); buf = []
                section = line[3:].strip()
            else:
                buf.append(line)
        flush()
    return chunks


def build_index(force: bool = False) -> list[dict]:
    """Embed all chunks once and cache them; rebuild only when the docs change."""
    chunks = chunk_docs()
    digest = hashlib.md5("".join(c["text"] for c in chunks).encode()).hexdigest()
    if INDEX_FILE.exists() and not force:
        cached = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        if cached.get("digest") == digest and cached.get("model") == EMBED_MODEL:
            return cached["chunks"]
    vectors = ollama.embed(model=EMBED_MODEL, input=[c["text"] for c in chunks]).embeddings
    for c, v in zip(chunks, vectors):
        c["vec"] = v
    INDEX_FILE.write_text(json.dumps({"digest": digest, "model": EMBED_MODEL, "chunks": chunks}), encoding="utf-8")
    return chunks


_INDEX = None


def search(query: str, k: int = 3) -> list[dict]:
    """Return the k chunks most similar to the query (cosine similarity)."""
    global _INDEX
    if _INDEX is None:
        _INDEX = build_index()
    mat = np.array([c["vec"] for c in _INDEX], dtype=np.float32)
    q = np.array(ollama.embed(model=EMBED_MODEL, input=[query]).embeddings[0], dtype=np.float32)
    sims = mat @ q / (np.linalg.norm(mat, axis=1) * np.linalg.norm(q) + 1e-9)
    top = np.argsort(-sims)[:k]
    return [{"source": _INDEX[i]["source"], "section": _INDEX[i]["section"],
             "text": _INDEX[i]["text"], "score": float(sims[i])} for i in top]


def context_block(hits: list[dict]) -> str:
    return "\n\n".join(f"[{i + 1}] ({h['source']} / {h['section']})\n{h['text']}"
                       for i, h in enumerate(hits))


RAG_INSTRUCTIONS = (
    "Answer the question using ONLY the course notes below. Cite the note number like [1]. "
    "If the notes do not contain the answer, say you could not find it in the course notes.\n\n"
    "Course notes:\n{context}\n\nQuestion: {question}"
)

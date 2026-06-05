#!/usr/bin/env python3
"""Minimal local RAG fallback for the AFG Visual Paradigm knowledge base.

This script deliberately avoids the Cognee graph path. It builds a small vector
index from the canonical report/guide/spec files using Ollama's OpenAI-compatible
embedding endpoint and stores it under .rag/.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


REPO_ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = REPO_ROOT / ".rag" / "local_minimal_index.json"
EMBEDDING_URL = os.environ.get("OLLAMA_EMBEDDING_URL", "http://localhost:11434/v1/embeddings")
EMBEDDING_MODEL = os.environ.get("OLLAMA_EMBEDDING_MODEL", "bge-m3")

CANONICAL_FILES = [
    "docs/knowledge-base/95-analisis-clic-a-clic-vp-afg.md",
    "docs/knowledge-base/96-guia-alumno-computer-use-vp-afg.md",
    "docs/knowledge-base/97-mapa-clics-computer-use.md",
    "docs/knowledge-base/98-guion-sesion-computer-use.md",
    "docs/knowledge-base/99-evidencia-ui-computer-use-2026-05-22.md",
    "docs/knowledge-base/visual-paradigm-click-map-afg.json",
    "docs/knowledge-base/90-trazabilidad.md",
    "docs/knowledge-base/README.md",
    "skills/iweb-afg-vp-computer-use/SKILL.md",
    "skills/iweb-afg-vp-computer-use/evals/evals.json",
    "specs/bdbol-afg-spec.json",
    "visual-paradigm-all-class-diagrams-export.json",
]


@dataclass
class Chunk:
    path: str
    index: int
    text: str
    embedding: list[float] | None = None


def read_file(rel_path: str) -> str:
    path = REPO_ROOT / rel_path
    if not path.is_file():
        raise FileNotFoundError(f"Missing canonical RAG source: {rel_path}")
    return path.read_text(encoding="utf-8", errors="ignore")


def chunk_text(path: str, text: str, max_chars: int = 1800, overlap: int = 250) -> list[Chunk]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[Chunk] = []
    current = ""

    def flush() -> None:
        nonlocal current
        if current.strip():
            chunks.append(Chunk(path=path, index=len(chunks), text=current.strip()))
            current = current[-overlap:] if overlap > 0 else ""

    for paragraph in paragraphs:
        if len(paragraph) > max_chars:
            flush()
            for start in range(0, len(paragraph), max_chars - overlap):
                piece = paragraph[start : start + max_chars].strip()
                if piece:
                    chunks.append(Chunk(path=path, index=len(chunks), text=piece))
            current = ""
            continue

        candidate = f"{current}\n\n{paragraph}".strip()
        if len(candidate) > max_chars:
            flush()
            current = paragraph
        else:
            current = candidate

    flush()
    return chunks


def embed_texts(texts: list[str], batch_size: int = 16) -> list[list[float]]:
    embeddings: list[list[float]] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        payload = json.dumps({"model": EMBEDDING_MODEL, "input": batch}).encode("utf-8")
        request = urllib.request.Request(
            EMBEDDING_URL,
            data=payload,
            headers={"Content-Type": "application/json", "Authorization": "Bearer ollama"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.load(response)
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama embedding request failed: {exc}") from exc

        rows = data.get("data") or []
        if len(rows) != len(batch):
            raise RuntimeError(f"Unexpected embedding response size: expected {len(batch)}, got {len(rows)}")
        embeddings.extend([row["embedding"] for row in rows])
    return embeddings


def cosine(a: Iterable[float], b: Iterable[float]) -> float:
    dot = 0.0
    norm_a = 0.0
    norm_b = 0.0
    for av, bv in zip(a, b):
        dot += av * bv
        norm_a += av * av
        norm_b += bv * bv
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (math.sqrt(norm_a) * math.sqrt(norm_b))


def build_index() -> None:
    chunks: list[Chunk] = []
    for rel_path in CANONICAL_FILES:
        chunks.extend(chunk_text(rel_path, read_file(rel_path)))

    embeddings = embed_texts([chunk.text for chunk in chunks])
    for chunk, embedding in zip(chunks, embeddings):
        chunk.embedding = embedding

    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.write_text(
        json.dumps(
            {
                "dataset": "visual-paradigm-iweb-afg",
                "mode": "local_minimal",
                "embedding_model": EMBEDDING_MODEL,
                "source_files": CANONICAL_FILES,
                "chunk_count": len(chunks),
                "chunks": [chunk.__dict__ for chunk in chunks],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"built {len(chunks)} chunks -> {INDEX_PATH}")


def load_index() -> list[Chunk]:
    if not INDEX_PATH.is_file():
        raise FileNotFoundError(f"Index not found: {INDEX_PATH}. Run build first.")
    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    chunks = []
    for item in data["chunks"]:
        chunks.append(Chunk(path=item["path"], index=item["index"], text=item["text"], embedding=item["embedding"]))
    return chunks


def retrieve(query: str, top_k: int) -> list[tuple[float, Chunk]]:
    chunks = load_index()
    query_embedding = embed_texts([query])[0]
    scored = [(cosine(query_embedding, chunk.embedding or []), chunk) for chunk in chunks]
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:top_k]


def print_results(results: list[tuple[float, Chunk]]) -> None:
    for rank, (score, chunk) in enumerate(results, start=1):
        preview = " ".join(chunk.text.split())
        if len(preview) > 900:
            preview = preview[:900] + "..."
        print(f"[{rank}] score={score:.4f} path={chunk.path} chunk={chunk.index}")
        print(preview)
        print()


def smoke() -> int:
    query = "¿Cuántas clases persistentes tiene la BD del sistema BDBOL y por qué?"
    results = retrieve(query, top_k=5)
    print_results(results)
    combined = "\n".join(chunk.text.lower() for _, chunk in results)
    required = ["8", "clases", "bd"]
    missing = [term for term in required if term not in combined]
    if missing:
        print(f"SMOKE FAIL: missing expected terms in retrieved context: {missing}", file=sys.stderr)
        return 1
    print("SMOKE OK: local RAG retrieved BDBOL class-count context")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Local minimal RAG fallback for visual-paradigm-iweb-afg")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("build", help="Build the local minimal vector index")
    query_parser = subparsers.add_parser("query", help="Retrieve context for a question")
    query_parser.add_argument("query")
    query_parser.add_argument("--top-k", type=int, default=5)
    subparsers.add_parser("smoke", help="Run canonical retrieval smoke test")
    args = parser.parse_args()

    if args.command == "build":
        build_index()
        return 0
    if args.command == "query":
        print_results(retrieve(args.query, top_k=args.top_k))
        return 0
    if args.command == "smoke":
        return smoke()
    raise AssertionError(args.command)


if __name__ == "__main__":
    raise SystemExit(main())

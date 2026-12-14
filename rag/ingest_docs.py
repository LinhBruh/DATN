"""Nạp tài liệu (PDF/MD/TXT) vào pgvector để làm RAG.

  python rag/ingest_docs.py                 # nạp toàn bộ rag/data/docs
  python rag/ingest_docs.py --reset         # xóa và nạp lại
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

import httpx
import psycopg

DOCS_DIR = Path(__file__).parent / "data" / "docs"
PG_DSN = os.getenv("PG_DSN", "postgresql://airq:airq_dev_pw@localhost:5432/airq")
OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
EMBED_MODEL = os.getenv("EMBED_MODEL", "bge-m3")
CHUNK_CHARS, OVERLAP = 1000, 150


def read_pages(path: Path) -> list[tuple[int, str]]:
    if path.suffix.lower() == ".pdf":
        import pymupdf

        with pymupdf.open(path) as doc:
            return [(i + 1, page.get_text()) for i, page in enumerate(doc)]
    return [(1, path.read_text(encoding="utf-8"))]


def chunk(pages: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Gộp đoạn văn tới ~CHUNK_CHARS ký tự, có chồng lấn để không mất ngữ cảnh."""
    # TODO (Lab 8)
    # Chia từng trang thành đoạn, gộp tới ~CHUNK_CHARS, chồng lấn OVERLAP ký tự.
    # Trả về list[(số trang, nội dung)]
    raise NotImplementedError("Lab 8: chunk")


def embed(texts: list[str]) -> list[list[float]]:
    # TODO (Lab 8)
    # POST {OLLAMA}/api/embed với {'model': ..., 'input': [...]}
    # Kết quả nằm ở khoá 'embeddings' (mỗi vector 1024 chiều với bge-m3)
    raise NotImplementedError("Lab 8: embed")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true")
    args = ap.parse_args()

    files = sorted(p for p in DOCS_DIR.iterdir() if p.suffix.lower() in {".pdf", ".md", ".txt"} and p.name != "README.md")
    if not files:
        print(f"Chưa có tài liệu trong {DOCS_DIR}. Xem rag/data/docs/README.md")
        return

    with psycopg.connect(PG_DSN) as conn:
        if args.reset:
            conn.execute("TRUNCATE rag.chunks")
        for f in files:
            chunks = chunk(read_pages(f))
            conn.execute("DELETE FROM rag.chunks WHERE doc_name = %s", (f.name,))
            for start in range(0, len(chunks), 16):
                batch = chunks[start:start + 16]
                vectors = embed([c for _, c in batch])
                with conn.cursor() as cur:
                    cur.executemany(
                        "INSERT INTO rag.chunks (doc_name, chunk_idx, page, content, metadata, embedding)"
                        " VALUES (%s, %s, %s, %s, %s, %s::vector)",
                        [
                            (f.name, start + i, page, text, json.dumps({"path": str(f.name)}), str(vec))
                            for i, ((page, text), vec) in enumerate(zip(batch, vectors))
                        ],
                    )
            conn.commit()
            print(f"{f.name}: {len(chunks)} chunk")


if __name__ == "__main__":
    main()

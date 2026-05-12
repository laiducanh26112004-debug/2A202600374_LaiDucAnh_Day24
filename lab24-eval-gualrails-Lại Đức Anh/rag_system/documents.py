from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Chunk:
    chunk_id: str
    source: str
    text: str


def load_markdown_documents(data_dir: Path) -> list[tuple[str, str]]:
    docs: list[tuple[str, str]] = []
    for path in sorted(data_dir.glob("*.md")):
        docs.append((path.name, path.read_text(encoding="utf-8")))
    if not docs:
        raise FileNotFoundError(f"No markdown documents found in {data_dir}")
    return docs


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[str]:
    clean = " ".join(text.split())
    chunks: list[str] = []
    start = 0
    while start < len(clean):
        end = min(start + chunk_size, len(clean))
        chunks.append(clean[start:end])
        if end == len(clean):
            break
        start = max(0, end - overlap)
    return chunks


def build_chunks(data_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for source, text in load_markdown_documents(data_dir):
        for idx, chunk in enumerate(chunk_text(text), start=1):
            chunks.append(Chunk(chunk_id=f"{source}:{idx}", source=source, text=chunk))
    return chunks

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_base_url: str
    groq_model: str
    top_k: int
    max_context_chars: int
    data_dir: Path
    index_dir: Path


def load_settings() -> Settings:
    load_dotenv('.env')
    return Settings(
        groq_api_key=os.getenv("GROQ_API_KEY", ""),
        groq_base_url=os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
        groq_model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        top_k=int(os.getenv("RAG_TOP_K", "4")),
        max_context_chars=int(os.getenv("RAG_MAX_CONTEXT_CHARS", "4000")),
        data_dir=ROOT / "datasets" / "documents",
        index_dir=ROOT / "storage" / "faiss",
    )

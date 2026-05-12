from __future__ import annotations

import time

from langsmith import traceable

from .config import Settings, load_settings
from .llm import call_groq
from .vector_store import FaissVectorStore


@traceable(name="faiss_retrieve", run_type="retriever")
def retrieve(question: str, settings: Settings) -> list[dict]:
    store = FaissVectorStore(settings.index_dir)
    return store.search(question, top_k=settings.top_k)


@traceable(name="groq_generate", run_type="llm")
def generate(question: str, contexts: list[dict], settings: Settings) -> str:
    return call_groq(question, contexts, settings)


@traceable(name="rag_answer", run_type="chain")
def answer_question(question: str, settings: Settings | None = None) -> dict:
    settings = settings or load_settings()
    start = time.perf_counter()
    contexts = retrieve(question, settings)
    answer = generate(question, contexts, settings)
    latency_ms = (time.perf_counter() - start) * 1000
    return {
        "question": question,
        "answer": answer,
        "contexts": contexts,
        "latency_ms": latency_ms,
        "model": settings.groq_model,
    }

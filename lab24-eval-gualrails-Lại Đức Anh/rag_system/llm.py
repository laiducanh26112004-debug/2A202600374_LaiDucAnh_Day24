from __future__ import annotations

import time

from openai import OpenAI, RateLimitError

from .config import Settings


SYSTEM_PROMPT = """You are a careful RAG assistant for Lab 24.
Answer only from the provided context. If the context is insufficient, say what is missing.
Return a concise answer with cited source file names."""


def build_prompt(question: str, contexts: list[dict], max_context_chars: int) -> str:
    context_text = "\n\n".join(
        f"[{idx}] source={item['source']} score={item['score']:.3f}\n{item['text']}"
        for idx, item in enumerate(contexts, start=1)
    )[:max_context_chars]
    return f"""Context:
{context_text}

Question:
{question}

Answer with citations to the source file names."""


def call_groq(question: str, contexts: list[dict], settings: Settings) -> str:
    if not settings.groq_api_key:
        raise RuntimeError("Missing GROQ_API_KEY. Copy .env.example to .env and fill the key.")
    client = OpenAI(api_key=settings.groq_api_key, base_url=settings.groq_base_url)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_prompt(question, contexts, settings.max_context_chars)},
    ]
    for attempt in range(5):
        try:
            response = client.chat.completions.create(
                model=settings.groq_model,
                messages=messages,
                temperature=0.1,
            )
            break
        except RateLimitError:
            if attempt == 4:
                raise
            time.sleep(1.5 * (attempt + 1))
    return response.choices[0].message.content or ""

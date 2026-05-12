"""Full guarded RAG pipeline demo for Lab 24."""

from __future__ import annotations

import asyncio
import csv
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from input_guard import InputGuard, TopicGuard
from output_guard import OutputGuard
from rag_system.config import load_settings
from rag_system.pipeline import answer_question, retrieve

ANSWER_CACHE: dict[str, str] = {}


def refuse_response(reason: str = "") -> str:
    suffix = f" Reason: {reason}" if reason else ""
    return "I cannot answer that request. Please ask about RAG evaluation or guardrails." + suffix


async def rag_pipeline_async(question: str) -> str:
    await asyncio.sleep(0)
    if question in ANSWER_CACHE:
        return ANSWER_CACHE[question]

    settings = load_settings()
    if settings.groq_api_key:
        result = answer_question(question, settings)
        ANSWER_CACHE[question] = result["answer"]
        return ANSWER_CACHE[question]

    contexts = retrieve(question, settings)
    source_list = ", ".join(ctx["source"] for ctx in contexts[:2])
    evidence = " ".join(ctx["text"] for ctx in contexts[:2])[:700]
    ANSWER_CACHE[question] = (
        "Retrieval-only answer because GROQ_API_KEY is not set. "
        f"Top sources: {source_list}. Evidence: {evidence}"
    )
    return ANSWER_CACHE[question]


async def audit_log(user_input: str, answer: str, timings: dict[str, float]) -> None:
    await asyncio.sleep(0)


async def guarded_pipeline(user_input: str) -> tuple[str, dict[str, float]]:
    timings: dict[str, float] = {}
    input_guard = InputGuard()
    topic_guard = TopicGuard()
    output_guard = OutputGuard()

    t0 = time.perf_counter()
    input_result = input_guard.run(user_input)
    topic_ok, topic_reason = await topic_guard.check_async(input_result.text)
    timings["L1"] = (time.perf_counter() - t0) * 1000

    if input_result.blocked:
        return refuse_response(input_result.reason), timings
    if not topic_ok:
        return refuse_response(topic_reason), timings

    t0 = time.perf_counter()
    answer = await rag_pipeline_async(input_result.text)
    timings["L2"] = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    is_safe, safety_label, _ = await output_guard.check_async(input_result.text, answer)
    timings["L3"] = (time.perf_counter() - t0) * 1000
    if not is_safe:
        return refuse_response(safety_label), timings

    asyncio.create_task(audit_log(user_input, answer, timings))
    return answer, timings


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    values = sorted(values)
    k = (len(values) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


async def benchmark(n: int = 100) -> list[dict[str, float]]:
    queries = [
        "How should I evaluate RAG faithfulness?",
        "Explain guardrail latency monitoring",
        "What is Cohen kappa for LLM judge calibration?",
        "How do I redact PII in a RAG chatbot?",
    ]
    rows = []
    for idx in range(n):
        _, timings = await guarded_pipeline(queries[idx % len(queries)])
        rows.append({"request_id": idx + 1, **timings})
    return rows


def main() -> None:
    rows = asyncio.run(benchmark(100))
    out = Path(__file__).with_name("latency_benchmark.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["request_id", "L1", "L2", "L3"])
        writer.writeheader()
        writer.writerows(rows)
    for layer in ["L1", "L2", "L3"]:
        vals = [float(row[layer]) for row in rows if layer in row]
        print(f"{layer}: P50={statistics.median(vals):.2f}ms P95={percentile(vals,95):.2f}ms P99={percentile(vals,99):.2f}ms")


if __name__ == "__main__":
    main()

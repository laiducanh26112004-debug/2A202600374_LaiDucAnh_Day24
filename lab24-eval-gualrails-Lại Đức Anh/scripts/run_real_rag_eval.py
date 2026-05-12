from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag_system.config import ROOT, load_settings
from rag_system.pipeline import answer_question, retrieve


def load_questions(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", default=str(ROOT / "datasets" / "questions" / "rag_test_questions.csv"))
    parser.add_argument("--output", default=str(ROOT / "phase-a" / "real_rag_results.csv"))
    parser.add_argument("--retrieval-only", action="store_true")
    args = parser.parse_args()

    settings = load_settings()
    rows = []
    for item in load_questions(Path(args.questions)):
        question = item["question"]
        expected_source = item["expected_source"]
        if args.retrieval_only:
            contexts = retrieve(question, settings)
            answer = ""
            latency_ms = 0.0
        else:
            result = answer_question(question, settings)
            contexts = result["contexts"]
            answer = result["answer"]
            latency_ms = result["latency_ms"]
        retrieved_sources = [ctx["source"] for ctx in contexts]
        rows.append({
            "question": question,
            "expected_source": expected_source,
            "top_source": retrieved_sources[0] if retrieved_sources else "",
            "source_hit": expected_source in retrieved_sources,
            "retrieved_sources": "|".join(retrieved_sources),
            "answer": answer,
            "latency_ms": round(latency_ms, 2),
        })

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    hit_rate = sum(row["source_hit"] for row in rows) / len(rows)
    print(f"Saved {len(rows)} rows to {output}")
    print(f"retrieval_source_hit_rate={hit_rate:.2%}")


if __name__ == "__main__":
    main()

"""CI threshold gate for RAGAS summary metrics."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_thresholds(values: list[str]) -> dict[str, float]:
    parsed = {}
    for value in values:
        key, raw = value.split("=", 1)
        parsed[key.replace("-", "_")] = float(raw)
    return parsed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary", default="phase-a/ragas_summary.json")
    parser.add_argument("--threshold", action="append", default=[])
    args = parser.parse_args()

    summary = json.loads(Path(args.summary).read_text(encoding="utf-8"))
    thresholds = parse_thresholds(args.threshold) or {
        "faithfulness": 0.75,
        "answer_relevancy": 0.70,
        "context_precision": 0.60,
        "context_recall": 0.65,
    }

    failures = []
    for metric, threshold in thresholds.items():
        score = float(summary.get(metric, 0.0))
        print(f"{metric}: score={score:.3f} threshold={threshold:.3f}")
        if score < threshold:
            failures.append((metric, score, threshold))

    if failures:
        print("Evaluation gate failed.")
        return 1
    print("Evaluation gate passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

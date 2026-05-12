from __future__ import annotations

import csv
from pathlib import Path


def cohen_kappa(a: list[str], b: list[str]) -> float:
    labels = sorted(set(a) | set(b))
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum((a.count(label) / n) * (b.count(label) / n) for label in labels)
    if expected == 1:
        return 1.0
    return (observed - expected) / (1 - expected)


def interpretation(kappa: float) -> str:
    if kappa < 0:
        return "worse than chance"
    if kappa < 0.2:
        return "slight agreement"
    if kappa < 0.4:
        return "fair agreement"
    if kappa < 0.6:
        return "moderate agreement"
    if kappa < 0.8:
        return "substantial agreement"
    return "almost perfect agreement"


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    with (root / "phase-b/human_labels.csv").open(encoding="utf-8") as f:
        human_rows = list(csv.DictReader(f))
    with (root / "phase-b/pairwise_results.csv").open(encoding="utf-8") as f:
        judge_rows = list(csv.DictReader(f))[: len(human_rows)]

    human = [row["human_winner"] for row in human_rows]
    judge = [row["winner_after_swap"] for row in judge_rows]
    kappa = cohen_kappa(human, judge)
    print(f"Cohen's kappa: {kappa:.3f}")
    print(f"Interpretation: {interpretation(kappa)}")


if __name__ == "__main__":
    main()

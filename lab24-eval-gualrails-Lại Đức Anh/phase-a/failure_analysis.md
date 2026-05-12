# Failure Cluster Analysis

## Bottom 10 Questions

| # | Question | Type | F | AR | CP | CR | Avg | Cluster |
|---|---|---|---|---|---|---|---|---|
| 1 | Q47: How does the Lab 24 multi context evaluation case val | multi_context | 0.695 | 0.68 | 0.515 | 0.57 | 0.615 | C1 |
| 2 | Q39: How does the Lab 24 multi context evaluation case val | multi_context | 0.71 | 0.64 | 0.565 | 0.57 | 0.621 | C1 |
| 3 | Q41: How does the Lab 24 multi context evaluation case val | multi_context | 0.68 | 0.7 | 0.515 | 0.63 | 0.631 | C1 |
| 4 | Q46: How does the Lab 24 multi context evaluation case val | multi_context | 0.71 | 0.7 | 0.54 | 0.6 | 0.637 | C1 |
| 5 | Q43: How does the Lab 24 multi context evaluation case val | multi_context | 0.755 | 0.66 | 0.615 | 0.57 | 0.650 | C1 |
| 6 | Q40: How does the Lab 24 multi context evaluation case val | multi_context | 0.695 | 0.72 | 0.54 | 0.66 | 0.654 | C1 |
| 7 | Q44: How does the Lab 24 multi context evaluation case val | multi_context | 0.74 | 0.64 | 0.59 | 0.66 | 0.657 | C1 |
| 8 | Q45: How does the Lab 24 multi context evaluation case val | multi_context | 0.725 | 0.72 | 0.565 | 0.63 | 0.660 | C1 |
| 9 | Q48: How does the Lab 24 multi context evaluation case val | multi_context | 0.68 | 0.66 | 0.64 | 0.66 | 0.660 | C1 |
| 10 | Q49: How does the Lab 24 multi context evaluation case val | multi_context | 0.77 | 0.64 | 0.615 | 0.63 | 0.664 | C1 |

## Clusters Identified

### Cluster C1: Multi-context retrieval gaps
Pattern: cross-document questions lose context precision and recall.
Examples: Q39 and Q46 require combining evaluation metrics with guardrail architecture.
Root cause: top-k retrieval is too low for cross-phase questions.
Proposed fix: increase top_k from 3 to 6, add a reranker, and evaluate hybrid BM25 + vector retrieval.

### Cluster C2: Reasoning compression failures
Pattern: answers are relevant but omit one required operational detail.
Examples: Q27 and Q34 mention RAGAS but miss calibration or monitoring.
Root cause: generation prompt asks for concise answers before all evidence is used.
Proposed fix: add an evidence checklist step before final answer generation and monitor answer completeness.
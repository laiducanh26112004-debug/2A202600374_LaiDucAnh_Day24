# Judge Bias Observations Report

| Bias | Measurement | Observation | Mitigation |
|---|---:|---|---|
| Position bias | 5/30 pairs changed after swap | About 16.7% of decisions were order-sensitive. | Swap-and-average with tie on disagreement. |
| Length bias | Longer answer won 18/30 | Judge prefers comprehensive answers even when concise answer is correct. | Add conciseness dimension and cap answer length. |

The final pipeline stores run1, run2, and winner_after_swap to make bias visible during audits.

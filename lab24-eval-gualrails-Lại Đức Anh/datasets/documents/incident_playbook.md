# Incident Playbook

When faithfulness drops, first check context precision. If both faithfulness and context precision fall, the likely cause is retrieval. Re-index the corpus, increase top-k, or add a reranker.

When latency increases, break down timing by input guardrails, retrieval, LLM generation, output guardrails, and audit logging. L1 and L3 should be fast; L2 is usually the largest cost because it calls the LLM.

When false positives rise, inspect blocked legitimate queries and group them by reason. Topic thresholds may be too strict, prompt-injection regex may be too broad, or the allowed domain may need updating.

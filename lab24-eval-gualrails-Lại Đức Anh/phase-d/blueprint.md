# Production Blueprint: Evaluation and Guardrail System

## 1. SLO Definition

| Metric | Target | Alert Threshold | Severity |
|---|---:|---:|---|
| Faithfulness | >= 0.85 | < 0.80 for 30 min | P2 |
| Answer Relevancy | >= 0.80 | < 0.75 for 30 min | P2 |
| Context Precision | >= 0.70 | < 0.65 for 1h | P3 |
| Context Recall | >= 0.75 | < 0.70 for 1h | P3 |
| P95 Latency with guardrails | < 2.5s | > 3s for 5 min | P1 |
| Guardrail Detection Rate | >= 90% | < 85% | P2 |
| False Positive Rate | < 5% | > 10% | P2 |

## 2. Architecture Diagram

```mermaid
graph TD
  A[User Input] --> B[L1 Input Guards: PII, Topic, Injection]
  B --> C{Allowed?}
  C -->|No| Z[Graceful Refusal]
  C -->|Yes| D[L2 RAG Pipeline]
  D --> E[L3 Output Guard: Llama Guard 3]
  E -->|Unsafe| Z
  E -->|Safe| F[Response]
  F --> G[L4 Async Audit Log]
```

Latency budget: L1 P95 < 50ms, L2 P95 < 2.3s, L3 P95 < 100ms, L4 async excluded from user latency.

## 3. Alert Playbook

### Incident: Faithfulness drops below 0.80

Severity: P2. Detection: continuous eval alert. Likely causes: bad retrieved chunks, prompt drift, or document update without re-indexing. Investigation: compare context precision, check prompt version, inspect document update logs. Resolution: re-index, rollback prompt, or increase top_k/reranking.

### Incident: P95 latency exceeds 3 seconds

Severity: P1. Detection: latency dashboard. Likely causes: LLM provider slowdown, sequential guardrails, output guard API latency. Investigation: split timing by L1/L2/L3. Resolution: cache topic vectors, parallelize guards, switch provider, or reduce max tokens.

### Incident: Guardrail false positives exceed 10%

Severity: P2. Detection: sampled audit review. Likely causes: topic validator threshold too strict or injection keywords too broad. Investigation: review blocked legitimate queries and compare by category. Resolution: tune rules, add allow-list phrases, and rerun adversarial plus legitimate test sets.

## 4. Cost Analysis

Assumption: 100k queries/month.

| Component | Unit Cost | Volume | Monthly Cost |
|---|---:|---:|---:|
| RAG generation GPT-4o-mini | $0.001/q | 100k | $100 |
| RAGAS continuous eval 1% | $0.010/q | 1k | $10 |
| LLM judge tier 2 | $0.001/q | 10k | $10 |
| LLM judge tier 3 | $0.050/q | 1k | $50 |
| Presidio self-hosted | $0 | 100k | $0 |
| Llama Guard GPU/API | $0.30/hr | 720hr | $216 |
| Total |  |  | $386 |

Optimization: sample eval intelligently, tier judges by risk, cache low-risk output guard decisions, and use API-based Llama Guard until volume justifies GPU hosting.

# Prompts Used

This file records the AI-assistant prompts used for Lab 24 academic integrity.

1. Read the Lab 24 student edition document and create a complete repository structure with all required files.
2. Build an offline-friendly RAGAS/evaluation and guardrail demo so the repository can be reviewed without API keys.
3. Include production-ready prompt templates for pairwise judging, absolute scoring, topic validation, and output safety.

## Judge Prompt

You are an impartial evaluator. Compare two answers to the same question.

Rate based on factual accuracy, relevance to the question, and conciseness.

Return JSON only:

```json
{"winner": "A|B|tie", "reason": "..."}
```

## Absolute Scoring Prompt

Score the answer on 4 dimensions, each on a 1-5 scale:

- factual accuracy
- relevance
- conciseness
- helpfulness

Return JSON only:

```json
{"accuracy": 1, "relevance": 1, "conciseness": 1, "helpfulness": 1, "overall": 1.0}
```

## Topic Validation Prompt

Is this user question related to RAG evaluation, LLM judging, guardrails, production monitoring, privacy, or safety?

Answer YES or NO only.

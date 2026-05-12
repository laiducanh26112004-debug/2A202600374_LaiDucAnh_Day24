# LangSmith Tracing

LangSmith tracing records the flow of an LLM application. For a RAG system, traces should include the user query, retrieved chunks, prompt, model name, latency, token usage, and final answer.

Tracing is enabled through environment variables: LANGSMITH_TRACING=true, LANGSMITH_API_KEY, LANGSMITH_PROJECT, and LANGSMITH_ENDPOINT. Functions can be decorated with traceable so retrieval, generation, and evaluation steps appear as separate spans.

Tracing helps debug production incidents. If faithfulness drops, the team can inspect whether the retriever returned bad chunks, whether the prompt changed, or whether the LLM ignored relevant context.

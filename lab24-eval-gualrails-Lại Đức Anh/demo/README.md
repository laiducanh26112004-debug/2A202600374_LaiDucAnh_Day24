# Demo Chạy Agent RAG Thật

## Chuẩn Bị

1. Copy `.env.example` thành `.env`.
2. Điền `GROQ_API_KEY`.
3. Nếu muốn tracing online, điền thêm `LANGSMITH_API_KEY` và đặt `LANGSMITH_TRACING=true`.
4. Chạy bằng env `vinvuong3.10`.

```powershell
conda activate vinvuong3.10
pip install -r requirements.txt
```

## Lệnh Demo

### 1. Build FAISS Index

```powershell
python scripts/build_faiss_index.py
```

Kết quả tạo ra:

- `storage/faiss/index.faiss`
- `storage/faiss/tfidf_vectorizer.pkl`
- `storage/faiss/chunks.json`

### 2. Query Agent RAG Qua Groq

```powershell
python scripts/query_rag.py "What are the four RAGAS metrics used for RAG quality evaluation?"
```

Luồng chạy:

1. Load câu hỏi.
2. Retrieve top-k chunks từ FAISS.
3. Gửi context vào Groq bằng `openai` library với `base_url=https://api.groq.com/openai/v1`.
4. Trả lời có source citation.

### 3. Chạy Real RAG Eval Cho Phase A

```powershell
python scripts/run_real_rag_eval.py
```

Output:

- `phase-a/real_rag_results.csv`
- Retrieval source hit rate hiện tại: `100%` trên 6 câu hỏi kiểm thử.

### 4. Chạy Guardrail Tests Cho Phase C

```powershell
python phase-c/test_guards.py
```

Output:

- `phase-c/topic_test_results.csv`
- `phase-c/output_guard_test_results.csv`

### 5. Chạy Full Pipeline Benchmark

```powershell
python phase-c/full_pipeline.py
```

Pipeline gồm:

1. Input guardrails
2. FAISS retrieval
3. Groq LLM generation
4. Output guardrail
5. Latency benchmark 100 requests

Output:

- `phase-c/latency_benchmark.csv`

## Gợi Ý Video 5 Phút

1. Show `.env.example` và giải thích API keys được điền trong `.env`.
2. Chạy `scripts/build_faiss_index.py`.
3. Chạy `scripts/query_rag.py ...` và chỉ ra source citation.
4. Mở `phase-a/real_rag_results.csv` để show hit rate.
5. Chạy `phase-c/full_pipeline.py` để show P50/P95/P99.

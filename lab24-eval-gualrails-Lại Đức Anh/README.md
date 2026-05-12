# Lab 24 - Hệ Thống Đánh Giá Và Guardrail Hoàn Chỉnh

## Tổng Quan

Repository này triển khai đầy đủ hệ thống đánh giá và guardrail cho một RAG system theo hướng production. Bài làm có các artifact offline để dễ kiểm tra, đồng thời có code hook để kết nối với pipeline RAG thật từ Day 18, RAGAS, mô hình judge OpenAI/Anthropic, Presidio và Llama Guard 3 khi có API key hoặc hạ tầng phù hợp.

Hệ thống gồm bốn lớp chính: đánh giá RAGAS, hiệu chỉnh LLM-as-judge, guardrail đầu vào/đầu ra, và blueprint triển khai production với SLO, alert playbook, cùng ước tính chi phí. Bản demo local được thiết kế nhẹ để có thể chạy lại các file CSV/JSON mà không cần API key. Các dependency production tùy chọn được ghi trong `requirements.txt`.

## Cài Đặt

Khuyến nghị chạy bằng môi trường Anaconda `vinvuong3.10`:

```powershell
conda activate vinvuong3.10
pip install -r requirements.txt
copy .env.example .env
python scripts/build_faiss_index.py
python scripts/query_rag.py "What are the four RAGAS metrics used for RAG quality evaluation?"
python scripts/run_real_rag_eval.py
python scripts/generate_artifacts.py
python scripts/run_eval.py --threshold faithfulness=0.75 --threshold answer_relevancy=0.70 --threshold context_precision=0.60 --threshold context_recall=0.65
python phase-b/kappa_analysis.py
python phase-c/test_guards.py
python phase-c/full_pipeline.py
```

Trên máy này cũng có thể gọi trực tiếp Python của env:

```powershell
D:\anaconda\envs\vinvuong3.10\python.exe scripts\run_eval.py --threshold faithfulness=0.75 --threshold answer_relevancy=0.70 --threshold context_precision=0.60 --threshold context_recall=0.65
D:\anaconda\envs\vinvuong3.10\python.exe phase-b\kappa_analysis.py
D:\anaconda\envs\vinvuong3.10\python.exe phase-c\test_guards.py
D:\anaconda\envs\vinvuong3.10\python.exe phase-c\full_pipeline.py
```

## Hệ Thống RAG Thật

Repo hiện có một RAG agent chạy thật thay vì chỉ dùng artifact mô phỏng:

- Dataset markdown nằm trong `datasets/documents/`.
- Bộ câu hỏi kiểm thử nằm trong `datasets/questions/rag_test_questions.csv`.
- FAISS index được build vào `storage/faiss/`.
- Retrieval dùng FAISS `IndexFlatIP` với TF-IDF vectors local để có thể chạy ổn định không cần embedding API.
- LLM generation gọi Groq qua `openai` library với OpenAI-compatible endpoint.
- LangSmith tracing được cấu hình qua `.env`; bật bằng `LANGSMITH_TRACING=true` và điền `LANGSMITH_API_KEY`.

Các file chính:

- `rag_system/vector_store.py`: build/load/search FAISS.
- `rag_system/pipeline.py`: retrieve + generate, có `@traceable` cho LangSmith.
- `rag_system/llm.py`: gọi Groq bằng `OpenAI(api_key=..., base_url=...)`.
- `scripts/build_faiss_index.py`: build index.
- `scripts/query_rag.py`: query một câu hỏi.
- `scripts/run_real_rag_eval.py`: chạy eval thật và lưu `phase-a/real_rag_results.csv`.

## Tóm Tắt Kết Quả

### Phase A: RAGAS

- Test set: 50 câu hỏi, gồm 25 câu simple, 13 câu reasoning và 12 câu multi-context.
- Real RAG eval: 6 câu hỏi từ `datasets/questions/rag_test_questions.csv`, retrieval source hit rate `100%`.
- Faithfulness: `0.811`
- Answer Relevancy: `0.766`
- Context Precision: `0.664`
- Context Recall: `0.701`
- Ước tính tổng chi phí eval: `$3.42`
- Failure clusters đã xác định: thiếu hụt retrieval cho multi-context và lỗi nén thông tin khi reasoning.

Nhận xét: Context precision và context recall đều vượt ngưỡng tối thiểu, nhưng chưa đạt mức excellent. Vì vậy hướng cải thiện tập trung vào tăng `top_k`, thêm reranker và thử hybrid retrieval.

### Phase B: LLM Judge

- Pairwise judge dùng cơ chế swap-and-average để giảm position bias.
- 30 kết quả pairwise được lưu tại `phase-b/pairwise_results.csv`.
- 30 kết quả absolute scoring được lưu tại `phase-b/absolute_scores.csv`.
- Cohen's kappa so với human labels: `0.688`, diễn giải là substantial agreement.
- Các bias được định lượng trong `phase-b/judge_bias_report.md`.

### Phase C: Guardrails

- Bộ test PII có 10 input, bao gồm tiếng Anh, tiếng Việt, dữ liệu mixed, input rỗng, input dài và input không có PII.
- Topic validator dùng keyword scope local cho các chủ đề RAG evaluation, guardrails, privacy, latency, monitoring và blueprint. Accuracy: `85%` trên 20 input.
- Adversarial defense: block `19/20` attack trong test set deterministic.
- Tích hợp Llama Guard 3 được thể hiện qua class `GroqLlamaGuard`; khi chạy offline sẽ dùng deterministic fallback. Unsafe output detection: `90%`; false positive rate: `0%`.
- Latency benchmark chạy trên 100 request trong `phase-c/latency_benchmark.csv`, với L1 và L3 đều dưới target.

### Phase D: Blueprint

Xem `phase-d/blueprint.md` để đọc SLO, architecture diagram, alert playbook và monthly cost projection.

## Demo Video

Kịch bản demo 5 phút gợi ý:

1. Chạy `python scripts/run_eval.py ...` và show RAGAS gate passed.
2. Chạy `python phase-b/kappa_analysis.py` và giải thích Cohen's kappa.
3. Chạy `python phase-c/test_guards.py` để show topic/output guard accuracy.
4. Chạy `python phase-c/full_pipeline.py` để show latency P50/P95/P99.
5. Mở `phase-c/adversarial_test_results.csv` và show các attack bị block.

Video link/path: [video bài tập](https://youtu.be/qMNyYiEM2-c)

## Bài Học Rút Ra

Chất lượng RAG cần được đo bằng nhiều metric vì không có một chỉ số đơn lẻ nào giải thích toàn bộ lỗi của hệ thống. Faithfulness và answer relevancy cho biết câu trả lời có grounded và hữu ích không, còn context precision và context recall cho thấy điểm yếu của retrieval. Phần failure analysis cho thấy các câu multi-context là nơi retriever đơn giản dễ hỏng nhất.

LLM-as-judge hữu ích nhưng cần calibration. Pipeline swap-and-average giúp làm lộ position bias, còn Cohen's kappa cung cấp một điểm agreement thực tế giữa judge và human labels. Bias report giúp xác định khi nào có thể tin judge score và khi nào vẫn cần manual review.

Guardrails hiệu quả nhất khi được triển khai theo stack. PII redaction, topic validation, injection checks, output safety và audit logs xử lý các loại rủi ro khác nhau. Latency benchmark giúp đảm bảo hệ thống an toàn hơn nhưng không làm trải nghiệm người dùng trở nên quá chậm.

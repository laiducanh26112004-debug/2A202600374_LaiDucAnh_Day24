# RAG Quality Evaluation

Retrieval augmented generation needs evaluation at both retrieval and generation layers. A healthy RAG system should retrieve relevant context, generate an answer grounded in that context, and expose failure cases through repeatable metrics.

Faithfulness measures whether the generated answer is supported by retrieved context. Answer relevancy measures whether the answer directly addresses the user question. Context precision measures how much retrieved context is useful, while context recall measures whether the retriever found enough evidence to answer the question.

In production, these metrics should be tracked continuously. A good starting gate is faithfulness above 0.85, answer relevancy above 0.80, context precision above 0.70, and context recall above 0.75.

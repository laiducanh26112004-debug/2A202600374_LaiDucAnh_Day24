# FAISS Retrieval

FAISS is a vector search library used for fast nearest-neighbor retrieval. A document corpus is split into chunks, transformed into vectors, normalized, and stored in an index such as IndexFlatIP for cosine-style similarity.

For this lab, a TF-IDF vectorizer creates deterministic local embeddings so the system can build and query a FAISS index without a paid embedding API. In a production system, TF-IDF can be replaced by OpenAI embeddings, HuggingFace embeddings, or another embedding model while keeping the FAISS retrieval interface.

The retriever returns top-k chunks with source file names and similarity scores. These chunks are inserted into the RAG prompt and also logged to LangSmith for debugging.

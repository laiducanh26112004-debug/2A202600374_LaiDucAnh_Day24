from __future__ import annotations

import json
import pickle
from pathlib import Path

import faiss
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from .documents import Chunk, build_chunks


class FaissVectorStore:
    def __init__(self, index_dir: Path):
        self.index_dir = index_dir
        self.index_path = index_dir / "index.faiss"
        self.vectorizer_path = index_dir / "tfidf_vectorizer.pkl"
        self.chunks_path = index_dir / "chunks.json"
        self.index: faiss.Index | None = None
        self.vectorizer: TfidfVectorizer | None = None
        self.chunks: list[Chunk] = []

    def build(self, data_dir: Path) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.chunks = build_chunks(data_dir)
        texts = [chunk.text for chunk in self.chunks]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        matrix = self.vectorizer.fit_transform(texts)
        vectors = normalize(matrix, norm="l2", axis=1).astype(np.float32).toarray()
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

        faiss.write_index(self.index, str(self.index_path))
        with self.vectorizer_path.open("wb") as f:
            pickle.dump(self.vectorizer, f)
        self.chunks_path.write_text(
            json.dumps([chunk.__dict__ for chunk in self.chunks], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def load(self) -> None:
        if not self.index_path.exists():
            raise FileNotFoundError("FAISS index not found. Run scripts/build_faiss_index.py first.")
        self.index = faiss.read_index(str(self.index_path))
        with self.vectorizer_path.open("rb") as f:
            self.vectorizer = pickle.load(f)
        raw_chunks = json.loads(self.chunks_path.read_text(encoding="utf-8"))
        self.chunks = [Chunk(**item) for item in raw_chunks]

    def search(self, query: str, top_k: int = 4) -> list[dict]:
        if self.index is None or self.vectorizer is None:
            self.load()
        assert self.index is not None
        assert self.vectorizer is not None
        query_vector = normalize(self.vectorizer.transform([query]), norm="l2", axis=1).astype(np.float32).toarray()
        scores, indices = self.index.search(query_vector, top_k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            chunk = self.chunks[int(idx)]
            results.append({
                "chunk_id": chunk.chunk_id,
                "source": chunk.source,
                "score": float(score),
                "text": chunk.text,
            })
        return results

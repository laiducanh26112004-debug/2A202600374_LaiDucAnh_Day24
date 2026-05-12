from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag_system.config import load_settings
from rag_system.vector_store import FaissVectorStore


def main() -> None:
    settings = load_settings()
    store = FaissVectorStore(settings.index_dir)
    store.build(settings.data_dir)
    print(f"Built FAISS index at {settings.index_dir}")
    print(f"Documents dir: {settings.data_dir}")


if __name__ == "__main__":
    main()

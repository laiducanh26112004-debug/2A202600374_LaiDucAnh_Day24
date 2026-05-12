from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag_system.config import load_settings
from rag_system.pipeline import answer_question, retrieve


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--retrieval-only", action="store_true")
    args = parser.parse_args()

    settings = load_settings()
    if args.retrieval_only:
        result = {"question": args.question, "contexts": retrieve(args.question, settings)}
    else:
        result = answer_question(args.question, settings)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""Build or rebuild the local FAISS index for CampusAI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from src.retriever import LocalFAISSRetriever


def main() -> None:
    parser = argparse.ArgumentParser(description="Build CampusAI local FAISS index.")
    parser.add_argument("--chunk-size", type=int, default=config.CHUNK_SIZE)
    parser.add_argument("--chunk-overlap", type=int, default=config.CHUNK_OVERLAP)
    parser.add_argument("--force-extract", action="store_true")
    parser.add_argument("--force-rebuild", action="store_true")
    args = parser.parse_args()

    index_dir = config.get_index_dir(args.chunk_size, args.chunk_overlap)
    retriever = LocalFAISSRetriever(
        embedding_model_name=config.EMBEDDING_MODEL_NAME,
        index_dir=index_dir,
        pdf_path=config.PDF_PATH,
        extracted_cache_path=config.EXTRACTED_PAGES_PATH,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    if args.force_rebuild or args.force_extract or not retriever.is_index_valid():
        manifest = retriever.build_index(force_extract=args.force_extract)
    else:
        manifest = retriever.load_or_build()

    print(json.dumps(manifest, indent=2))
    if manifest["chunks_over_token_limit"] > 0:
        print(
            f"WARNING: {manifest['chunks_over_token_limit']} chunks exceed "
            f"embedding max_seq_length ({manifest['max_seq_length']})."
        )
    else:
        print(
            f"OK: All {manifest['num_chunks']} chunks fit within "
            f"embedding token limit ({manifest['max_seq_length']})."
        )


if __name__ == "__main__":
    main()

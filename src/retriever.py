"""Local CPU embedding + FAISS vector index builder and retriever."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.chunker import chunk_pages
from src.pdf_loader import extract_pdf


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def load_embedding_model(model_name: str) -> SentenceTransformer:
    """Load the local SentenceTransformer model on CPU, preferring offline cache."""
    try:
        return SentenceTransformer(model_name, device="cpu", local_files_only=True)
    except Exception:
        # First-time download when not yet cached locally
        return SentenceTransformer(model_name, device="cpu")


class LocalFAISSRetriever:
    """Exact cosine-similarity retriever backed by local FAISS IndexFlatIP."""

    def __init__(
        self,
        embedding_model_name: str,
        index_dir: Path,
        pdf_path: Path,
        extracted_cache_path: Path,
        chunk_size: int,
        chunk_overlap: int,
        embed_model: Optional[SentenceTransformer] = None,
    ) -> None:
        self.embedding_model_name = embedding_model_name
        self.index_dir = Path(index_dir)
        self.pdf_path = Path(pdf_path)
        self.extracted_cache_path = Path(extracted_cache_path)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.index_path = self.index_dir / "index.faiss"
        self.chunks_path = self.index_dir / "chunks.jsonl"
        self.manifest_path = self.index_dir / "manifest.json"

        self.embed_model = embed_model
        self.index: Optional[faiss.Index] = None
        self.chunks: List[Dict] = []
        self.manifest: Dict = {}

    def _ensure_embed_model(self) -> SentenceTransformer:
        if self.embed_model is None:
            # Avoid HuggingFace Hub network calls once cached locally
            os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
            self.embed_model = load_embedding_model(self.embedding_model_name)
        return self.embed_model

    def is_index_valid(self) -> bool:
        if not (self.index_path.exists() and self.chunks_path.exists() and self.manifest_path.exists()):
            return False
        try:
            manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        except Exception:
            return False
        return (
            manifest.get("embedding_model") == self.embedding_model_name
            and manifest.get("chunk_size") == self.chunk_size
            and manifest.get("chunk_overlap") == self.chunk_overlap
            and manifest.get("pdf_name") == self.pdf_path.name
        )

    def build_index(self, force_extract: bool = False) -> Dict:
        """Extract PDF, chunk with token checks, embed locally, and save FAISS index."""
        model = self._ensure_embed_model()
        max_seq_len = int(getattr(model, "max_seq_length", 256))

        pages = extract_pdf(self.pdf_path, cache_path=self.extracted_cache_path, force=force_extract)
        chunks, stats = chunk_pages(
            pages,
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            tokenizer=model.tokenizer,
            max_seq_length=max_seq_len,
        )

        texts = [c["text"] for c in chunks]
        embeddings = model.encode(
            texts,
            batch_size=64,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        ).astype("float32")

        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(embeddings)

        self.index_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(self.index_path))
        with self.chunks_path.open("w", encoding="utf-8") as f:
            for c in chunks:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")

        manifest = {
            "pdf_name": self.pdf_path.name,
            "pdf_sha256": _sha256_file(self.pdf_path),
            "num_pages": len(pages),
            "embedding_model": self.embedding_model_name,
            "embedding_dim": dim,
            "max_seq_length": max_seq_len,
            **stats,
        }
        self.manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        self.index = index
        self.chunks = chunks
        self.manifest = manifest
        return manifest

    def load_or_build(self, force_rebuild: bool = False) -> Dict:
        """Load existing index if valid; otherwise build automatically."""
        if not force_rebuild and self.is_index_valid():
            self.index = faiss.read_index(str(self.index_path))
            self.chunks = []
            with self.chunks_path.open("r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        self.chunks.append(json.loads(line))
            self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
            self._ensure_embed_model()
            return self.manifest
        return self.build_index()

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """Return top-k chunks sorted by cosine similarity (highest first)."""
        if self.index is None or not self.chunks:
            self.load_or_build()
        model = self._ensure_embed_model()
        q_emb = model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True,
        ).astype("float32")
        scores, indices = self.index.search(q_emb, top_k)
        results: List[Dict] = []
        for rank, (score, idx) in enumerate(zip(scores[0], indices[0]), start=1):
            if idx < 0 or idx >= len(self.chunks):
                continue
            item = dict(self.chunks[idx])
            item["score"] = round(float(score), 4)
            item["rank"] = rank
            results.append(item)
        return results

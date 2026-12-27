"""End-to-end grounded RAG pipeline for CampusAI."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import config
from src.llm_client import LocalOllamaClient
from src.retriever import LocalFAISSRetriever


SYSTEM_PROMPT = f"""You are CampusAI, a strict, accurate document question-answering assistant.
Answer the user's question using ONLY the facts directly stated in the provided document excerpts below.

Strict rules:
1. Do NOT use outside knowledge, guesses, or assumptions.
2. Copy numbers, course codes, titles, credits, and names accurately from the excerpts.
3. Keep the answer concise, clear, and factual. Do NOT invent extra details, citations, or page numbers.
4. If the excerpts do NOT clearly contain the answer to the question, reply with this exact sentence and nothing else:
{config.NOT_FOUND_RESPONSE}"""


def _format_context(chunks: List[Dict]) -> str:
    blocks: List[str] = []
    for i, c in enumerate(chunks, start=1):
        printed = f" | Printed Page {c['printed_page']}" if c.get("printed_page") is not None else ""
        header = f"[Excerpt {i} | PDF Page {c['pdf_page']}{printed}]"
        blocks.append(f"{header}\n{c['text']}")
    return "\n\n---\n\n".join(blocks)


def _is_refusal(answer: str) -> bool:
    norm = re.sub(r"[^a-z0-9\s]", "", answer.lower()).strip()
    target = re.sub(r"[^a-z0-9\s]", "", config.NOT_FOUND_RESPONSE.lower()).strip()
    if norm == target:
        return True
    refusal_phrases = [
        "i could not find this information",
        "not found in the provided document",
        "not mentioned in the provided document",
        "not provided in the excerpts",
        "does not contain information about",
        "does not mention",
        "no information in the provided document",
        "not stated in the provided",
        "cannot be found in the provided",
    ]
    return any(p in norm for p in refusal_phrases) and len(norm) < 160


@dataclass
class RAGResult:
    question: str
    answer: str
    is_not_found: bool
    source_pdf_page: Optional[int]
    source_printed_page: Optional[int]
    source_passage: str
    retrieved_pages: List[int]
    retrieved_printed_pages: List[Optional[int]]
    retrieved_chunks: List[Dict] = field(default_factory=list)
    top_similarity: float = 0.0
    retrieval_time_s: float = 0.0
    generation_time_s: float = 0.0
    total_time_s: float = 0.0
    prompt_eval_count: int = 0
    eval_count: int = 0


class CampusAIRAG:
    """Coordinates local FAISS retrieval and local Ollama generation."""

    def __init__(
        self,
        chunk_size: int = config.CHUNK_SIZE,
        chunk_overlap: int = config.CHUNK_OVERLAP,
        top_k: int = config.TOP_K,
        min_relevance_score: float = config.MIN_RELEVANCE_SCORE,
        embed_model=None,
    ) -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.top_k = top_k
        self.min_relevance_score = min_relevance_score

        self.retriever = LocalFAISSRetriever(
            embedding_model_name=config.EMBEDDING_MODEL_NAME,
            index_dir=config.get_index_dir(chunk_size, chunk_overlap),
            pdf_path=config.PDF_PATH,
            extracted_cache_path=config.EXTRACTED_PAGES_PATH,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            embed_model=embed_model,
        )
        self.llm = LocalOllamaClient(
            base_url=config.OLLAMA_BASE_URL,
            model=config.MODEL_NAME,
            temperature=config.TEMPERATURE,
            seed=config.SEED,
            num_ctx=config.NUM_CTX,
            num_predict=config.NUM_PREDICT,
            timeout_s=config.REQUEST_TIMEOUT_S,
        )

    def ensure_ready(self, force_rebuild: bool = False) -> Dict:
        return self.retriever.load_or_build(force_rebuild=force_rebuild)

    def answer_question(self, question: str) -> RAGResult:
        question = question.strip()
        if not question:
            raise ValueError("Please enter a non-empty question.")

        t_start = time.perf_counter()

        # 1. Local semantic retrieval
        t_ret0 = time.perf_counter()
        chunks = self.retriever.retrieve(question, top_k=self.top_k)
        retrieval_time_s = time.perf_counter() - t_ret0

        retrieved_pages = [c["pdf_page"] for c in chunks]
        retrieved_printed = [c.get("printed_page") for c in chunks]
        top_sim = chunks[0]["score"] if chunks else 0.0

        # Guardrail: refuse immediately if retrieval finds nothing relevant
        if not chunks or top_sim < self.min_relevance_score:
            total_s = time.perf_counter() - t_start
            return RAGResult(
                question=question,
                answer=config.NOT_FOUND_RESPONSE,
                is_not_found=True,
                source_pdf_page=None,
                source_printed_page=None,
                source_passage="",
                retrieved_pages=retrieved_pages,
                retrieved_printed_pages=retrieved_printed,
                retrieved_chunks=chunks,
                top_similarity=top_sim,
                retrieval_time_s=round(retrieval_time_s, 3),
                generation_time_s=0.0,
                total_time_s=round(total_s, 3),
            )

        # 2. Local LLM generation via Ollama
        context_str = _format_context(chunks)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Document Excerpts:\n\n{context_str}\n\n"
                    f"Question: {question}\n\n"
                    "Answer strictly using only the excerpts above. "
                    f"If not found, reply exactly: {config.NOT_FOUND_RESPONSE}"
                ),
            },
        ]

        t_gen0 = time.perf_counter()
        llm_resp = self.llm.chat(messages)
        generation_time_s = time.perf_counter() - t_gen0
        total_s = time.perf_counter() - t_start

        raw_answer = llm_resp.text.strip()
        not_found = _is_refusal(raw_answer) or not raw_answer

        if not_found:
            return RAGResult(
                question=question,
                answer=config.NOT_FOUND_RESPONSE,
                is_not_found=True,
                source_pdf_page=None,
                source_printed_page=None,
                source_passage="",
                retrieved_pages=retrieved_pages,
                retrieved_printed_pages=retrieved_printed,
                retrieved_chunks=chunks,
                top_similarity=top_sim,
                retrieval_time_s=round(retrieval_time_s, 3),
                generation_time_s=round(generation_time_s, 3),
                total_time_s=round(total_s, 3),
                prompt_eval_count=llm_resp.prompt_eval_count,
                eval_count=llm_resp.eval_count,
            )

        top_chunk = chunks[0]
        return RAGResult(
            question=question,
            answer=raw_answer,
            is_not_found=False,
            source_pdf_page=top_chunk["pdf_page"],
            source_printed_page=top_chunk.get("printed_page"),
            source_passage=top_chunk["text"],
            retrieved_pages=retrieved_pages,
            retrieved_printed_pages=retrieved_printed,
            retrieved_chunks=chunks,
            top_similarity=top_sim,
            retrieval_time_s=round(retrieval_time_s, 3),
            generation_time_s=round(generation_time_s, 3),
            total_time_s=round(total_s, 3),
            prompt_eval_count=llm_resp.prompt_eval_count,
            eval_count=llm_resp.eval_count,
        )

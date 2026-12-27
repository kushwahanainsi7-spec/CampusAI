"""Page-aware text chunking with embedding token-limit verification."""

from __future__ import annotations

from typing import Dict, List, Tuple


def _find_split_point(text: str, start: int, end: int) -> int:
    """Prefer breaking on paragraph, line, sentence, or space boundaries."""
    window = text[start:end]
    min_pos = int(len(window) * 0.55)
    for sep in ("\n\n", "\n", ". ", "; ", " "):
        idx = window.rfind(sep, min_pos)
        if idx != -1:
            return start + idx + len(sep)
    return end


def split_page_text(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    """Split a single page's text into overlapping character chunks."""
    text = text.strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks: List[str] = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + chunk_size, n)
        if end < n:
            split_at = _find_split_point(text, start, end)
        else:
            split_at = n

        piece = text[start:split_at].strip()
        if piece:
            chunks.append(piece)

        if split_at >= n:
            break

        next_start = max(start + 1, split_at - chunk_overlap)
        start = next_start

    return chunks


def _count_tokens(text: str, tokenizer) -> int:
    if tokenizer is None:
        # Rough fallback only when tokenizer is unavailable
        return max(1, len(text) // 4)
    encoded = tokenizer.encode(text, add_special_tokens=True, truncation=False)
    return len(encoded)


def chunk_pages(
    pages: List[Dict],
    chunk_size: int = 500,
    chunk_overlap: int = 100,
    tokenizer=None,
    max_seq_length: int = 256,
) -> Tuple[List[Dict], Dict]:
    """Create overlapping chunks with page metadata and check token limits.

    We explicitly measure token lengths against the embedding model's
    `max_seq_length` so chunks are never silently truncated.
    """
    chunks: List[Dict] = []
    chunk_idx = 0
    token_lengths: List[int] = []
    over_limit_count = 0

    for page in pages:
        page_text = page.get("text", "").strip()
        if not page_text:
            continue

        pdf_page = page["pdf_page"]
        printed_page = page.get("printed_page")
        raw_pieces = split_page_text(page_text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

        for piece in raw_pieces:
            tok_len = _count_tokens(piece, tokenizer)
            is_over = tok_len > max_seq_length
            if is_over:
                over_limit_count += 1
            token_lengths.append(tok_len)

            chunks.append(
                {
                    "chunk_id": chunk_idx,
                    "pdf_page": pdf_page,
                    "printed_page": printed_page,
                    "char_len": len(piece),
                    "token_len": tok_len,
                    "exceeds_token_limit": is_over,
                    "text": piece,
                }
            )
            chunk_idx += 1

    stats = {
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap,
        "num_chunks": len(chunks),
        "max_seq_length": max_seq_length,
        "avg_char_len": round(sum(c["char_len"] for c in chunks) / max(len(chunks), 1), 1),
        "max_char_len": max((c["char_len"] for c in chunks), default=0),
        "avg_token_len": round(sum(token_lengths) / max(len(token_lengths), 1), 1),
        "max_token_len": max(token_lengths, default=0),
        "chunks_over_token_limit": over_limit_count,
    }
    return chunks, stats

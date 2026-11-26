"""
Character-based text chunking for the RAG pipeline.

Chunks are created separately for each PDF page so page citations remain exact.
"""

from typing import Any


def _choose_chunk_end(text: str, start: int, proposed_end: int) -> int:
    """
    Prefer a paragraph, sentence, or word boundary near the proposed end.
    Falls back to the proposed character position when no good boundary exists.
    """
    minimum_end = start + max(1, int((proposed_end - start) * 0.65))
    candidates = [
        text.rfind("\n", minimum_end, proposed_end),
        text.rfind(". ", minimum_end, proposed_end),
        text.rfind("; ", minimum_end, proposed_end),
        text.rfind(" ", minimum_end, proposed_end),
    ]
    boundary = max(candidates)

    if boundary > start:
        # Include punctuation where appropriate; whitespace is stripped below.
        if text[boundary:boundary + 1] in {".", ";"}:
            return boundary + 1
        return boundary

    return proposed_end


def create_chunks(
    pages: list[dict[str, Any]],
    chunk_size: int = 700,
    overlap: int = 80,
) -> list[dict[str, Any]]:
    """
    Split extracted PDF pages into overlapping chunks.

    Args:
        pages: List of {"page_number": int, "text": str} from extract_pdf_text.
        chunk_size: Maximum target characters per chunk (recommended 500–800).
        overlap: Number of characters repeated between adjacent chunks (50–100).

    Returns:
        A list of chunks with stable IDs, page numbers, and character offsets.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0:
        raise ValueError("overlap cannot be negative.")

    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")

    chunks = []

    for page in pages:
        page_number = page.get("page_number")
        page_text = (page.get("text") or "").strip()

        if not isinstance(page_number, int) or page_number < 1:
            raise ValueError("Every page must have a positive integer page_number.")

        if not page_text:
            continue

        start = 0
        chunk_number = 1

        while start < len(page_text):
            proposed_end = min(start + chunk_size, len(page_text))

            if proposed_end < len(page_text):
                end = _choose_chunk_end(page_text, start, proposed_end)
            else:
                end = proposed_end

            chunk_text = page_text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": f"page-{page_number}-chunk-{chunk_number}",
                    "page_number": page_number,
                    "text": chunk_text,
                    "start_char": start,
                    "end_char": end,
                })
                chunk_number += 1

            if end >= len(page_text):
                break

            # Move forward while retaining the requested overlap.
            next_start = max(0, end - overlap)
            if next_start <= start:
                next_start = end

            start = next_start

    return chunks

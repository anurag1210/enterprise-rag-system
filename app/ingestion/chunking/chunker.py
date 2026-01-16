from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, Iterator, List

from app.ingestion.chunking.rules import ChunkingConfig, normalize_text, split_paragraphs


@dataclass(frozen=True)
class TextChunk:
    document_id: str
    page_number: int
    chunk_id: str
    text: str
    char_count: int
    metadata: Dict[str, Any]


def _make_chunk_id(document_id: str, page_number: int, chunk_index: int) -> str:
    # Stable, human-readable chunk IDs (good for debugging + eval)
    return f"{document_id}::p{page_number:04d}::c{chunk_index:03d}"


def chunk_page_text(
    *,
    document_id: str,
    page_number: int,
    page_text: str,
    base_metadata: Dict[str, Any],
    cfg: ChunkingConfig,
) -> List[TextChunk]:
    """
    Chunk a single page into semantic chunks.
    Strategy:
      1) Split into paragraphs.
      2) Accumulate paragraphs until max_chars.
      3) Apply overlap by carrying tail chars into next chunk.
    """
    cleaned = normalize_text(page_text)
    if not cleaned:
        return []

    paragraphs = split_paragraphs(page_text)

    chunks: List[TextChunk] = []
    buf = ""
    chunk_index = 1

    def emit(current: str) -> None:
        nonlocal chunk_index
        text = normalize_text(current)
        if len(text) < cfg.min_chars:
            return
        chunk_id = _make_chunk_id(document_id, page_number, chunk_index)
        chunks.append(
            TextChunk(
                document_id=document_id,
                page_number=page_number,
                chunk_id=chunk_id,
                text=text,
                char_count=len(text),
                metadata={
                    **(base_metadata or {}),
                    "chunk_index": chunk_index,
                    "max_chars": cfg.max_chars,
                    "overlap_chars": cfg.overlap_chars,
                },
            )
        )
        chunk_index += 1

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        # If adding this paragraph stays within budget, accumulate
        if not buf:
            candidate = para
        else:
            candidate = buf + "\n\n" + para

        if len(candidate) <= cfg.max_chars:
            buf = candidate
            continue

        # If buffer already has content, emit it
        if buf:
            emit(buf)

            # Start new buffer with overlap tail from previous buf
            tail = buf[-cfg.overlap_chars :] if cfg.overlap_chars > 0 else ""
            buf = (tail + "\n\n" + para).strip() if tail else para
        else:
            # Single paragraph longer than max_chars:
            # hard-split it into chunks with overlap
            text = normalize_text(para)
            start = 0
            while start < len(text):
                end = min(start + cfg.max_chars, len(text))
                slice_ = text[start:end]
                emit(slice_)
                if end == len(text):
                    break
                # overlap by stepping back
                start = max(0, end - cfg.overlap_chars)
            buf = ""

    # Emit remaining
    if buf:
        emit(buf)

    return chunks


def chunk_pages(
    pages: Iterable[Dict[str, Any]],
    cfg: ChunkingConfig | None = None,
) -> Iterator[Dict[str, Any]]:
    """
    pages: iterator of dicts from page-level JSONL.
    yields: chunk-level dicts (JSON-serializable).
    """
    cfg = cfg or ChunkingConfig()

    for page in pages:
        document_id = page["document_id"]
        page_number = int(page["page_number"])
        text = page.get("text", "") or ""
        base_metadata = page.get("metadata", {}) or {}

        chunks = chunk_page_text(
            document_id=document_id,
            page_number=page_number,
            page_text=text,
            base_metadata=base_metadata,
            cfg=cfg,
        )

        for c in chunks:
            yield {
                "document_id": c.document_id,
                "page_number": c.page_number,
                "chunk_id": c.chunk_id,
                "text": c.text,
                "char_count": c.char_count,
                "metadata": c.metadata,
            }
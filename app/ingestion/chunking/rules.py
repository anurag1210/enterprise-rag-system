from __future__ import annotations

import re
from dataclasses import dataclass

WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Normalize whitespace for consistent chunk text."""
    text = text.replace("\u00a0", " ")
    text = WHITESPACE_RE.sub(" ", text)
    return text.strip()


def split_paragraphs(text: str) -> list[str]:
    """
    Heuristic paragraph splitter.
    - Prefer splitting on blank lines (keeps semantic boundaries).
    - Fallback to splitting on single newlines.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    parts = [p.strip() for p in re.split(r"\n\s*\n+", text) if p.strip()]
    if parts:
        return parts
    return [p.strip() for p in text.split("\n") if p.strip()]


@dataclass(frozen=True)
class ChunkingConfig:
    # Start with char-based chunking for simplicity.
    # We'll tune and optionally switch to token-based later.
    max_chars: int = 1200
    overlap_chars: int = 150
    min_chars: int = 200
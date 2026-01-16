from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Dict, Any
import re

import fitz  # PyMuPDF


_whitespace_re = re.compile(r"\s+")


def _clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = _whitespace_re.sub(" ", text).strip()
    return text


@dataclass(frozen=True)
class PDFPage:
    document_id: str
    source_path: str
    page_number: int  # 1-based
    text: str
    char_count: int
    metadata: Dict[str, Any]


def iter_pdf_pages(pdf_path: Path) -> Iterator[PDFPage]:
    pdf_path = pdf_path.expanduser().resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF: {pdf_path}")

    document_id = pdf_path.name

    with fitz.open(pdf_path) as doc:
        total_pages = doc.page_count
        for i in range(total_pages):
            page = doc.load_page(i)
            raw = page.get_text("text") or ""
            cleaned = _clean_text(raw)

            yield PDFPage(
                document_id=document_id,
                source_path=str(pdf_path),
                page_number=i + 1,
                text=cleaned,
                char_count=len(cleaned),
                metadata={"total_pages": total_pages},
            )


def extract_pdf_pages(pdf_path: Path, min_chars: int = 20) -> list[PDFPage]:
    pages: list[PDFPage] = []
    for p in iter_pdf_pages(pdf_path):
        if p.char_count >= min_chars:
            pages.append(p)
    return pages
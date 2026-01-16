from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from app.ingestion.loaders.pdf_loader import extract_pdf_pages

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")


def write_jsonl(path: Path, records: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def ingest_pdfs(raw_dir: Path = RAW_DIR, out_dir: Path = OUT_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    pdfs = sorted(raw_dir.glob("*.pdf"))
    if not pdfs:
        raise SystemExit(f"No PDFs found in {raw_dir.resolve()}")

    for pdf_path in pdfs:
        pages = extract_pdf_pages(pdf_path)

        out_path = out_dir / f"{pdf_path.stem}.jsonl"
        records = []
        for p in pages:
            records.append(
                {
                    "document_id": p.document_id,
                    "source_path": p.source_path,
                    "page_number": p.page_number,
                    "text": p.text,
                    "char_count": p.char_count,
                    "metadata": p.metadata,
                }
            )

        write_jsonl(out_path, records)
        print(f"[OK] {pdf_path.name}: {len(records)} pages -> {out_path}")


if __name__ == "__main__":
    ingest_pdfs()
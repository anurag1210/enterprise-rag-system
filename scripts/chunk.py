from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator, Dict, Any

from app.ingestion.chunking.chunker import chunk_pages
from app.ingestion.chunking.rules import ChunkingConfig


PROCESSED_DIR = Path("data/processed")


def read_jsonl(path: Path) -> Iterator[Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def write_jsonl(path: Path, records: Iterable[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main() -> None:
    # Pick the first non-chunks jsonl in processed/
    candidates = sorted(
        p for p in PROCESSED_DIR.glob("*.jsonl")
        if not p.name.endswith("_chunks.jsonl")
    )
    if not candidates:
        raise SystemExit(f"No page-level JSONL found in {PROCESSED_DIR.resolve()}")

    in_path = candidates[0]
    out_path = in_path.with_name(f"{in_path.stem}_chunks.jsonl")

    cfg = ChunkingConfig(max_chars=1200, overlap_chars=150, min_chars=200)

    pages = read_jsonl(in_path)
    chunks = chunk_pages(pages, cfg=cfg)
    write_jsonl(out_path, chunks)

    print(f"[OK] Chunked: {in_path.name} -> {out_path.name}")


if __name__ == "__main__":
    main()
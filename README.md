# Enterprise RAG System (Production-Style MVP)

An end-to-end Retrieval-Augmented Generation (RAG) system designed like a real enterprise service:
document ingestion → smart chunking → embeddings + vector storage → retrieval → grounded answers with citations,
plus evaluation and observability hooks.

## Why this project
Most “chat with PDF” demos fail in production due to weak ingestion, poor chunking, lack of evaluation, and no monitoring.
This project focuses on production-grade fundamentals: traceability, metadata, eval, cost/latency tracking, and deployability.

## Architecture (high level)
1) Ingestion Service
- Load PDF/DOCX/TXT
- OCR for scanned PDFs (optional)
- Structure-aware chunking + metadata
- Chunk validation

##Architecture Diagram

                ┌──────────────────────────────┐
                │      data/raw (PDFs)         │
                └──────────────┬───────────────┘
                               │
                               ▼
        ┌────────────────────────────────────────────┐
        │ Day 2: Ingestion (DONE)                    │
        │ PyMuPDF → page-level extraction            │
        │ Output: data/processed/*.jsonl (pages)     │
        └──────────────┬─────────────────────────────┘
                       │
                       ▼
        ┌────────────────────────────────────────────┐
        │ Day 3: Chunking (NEXT)                      │
        │ page text → semantic chunks + overlap       │
        │ preserve: document_id, page_number          │
        │ Output: data/processed/*_chunks.jsonl       │
        └──────────────┬─────────────────────────────┘
                       │
                       ▼
        ┌────────────────────────────────────────────┐
        │ Day 4: Embeddings + Vector Store            │
        │ chunk text → embeddings                     │
        │ store in Chroma (or other) with metadata    │
        └──────────────┬─────────────────────────────┘
                       │
                       ▼
        ┌────────────────────────────────────────────┐
        │ Day 5: Retrieval                             │
        │ query → retrieve top-k chunks + filters      │
        │ Output: relevant context + citations         │
        └──────────────┬─────────────────────────────┘
                       │
                       ▼
        ┌────────────────────────────────────────────┐
        │ Day 6: RAG Answering                         │
        │ prompt packing + LLM answer                  │
        │ Output: grounded answer + cited pages        │
        └──────────────┬─────────────────────────────┘
                       │
                       ▼
        ┌────────────────────────────────────────────┐
        │ Day 7+: Quality + Production Signals         │
        │ Evaluation (RAGAS / judge)                   │
        │ Observability (Phoenix traces, cost/latency) │
        │ Docker + API security                         │
        └────────────────────────────────────────────┘




2) Retrieval & Generation
- Embeddings + Vector DB
- Retriever (top-k + metadata filters)
- RAG prompt w/ context packing
- Answer with citations (document + page)

3) Evaluation & Observability
- Golden dataset + automated scoring (RAGAS / LLM-as-judge)
- Tracing + latency/token/cost metrics (Phoenix/LangSmith style)

## Tech Stack
- FastAPI
- LlamaIndex or LangChain
- Chroma vector DB
- OpenAI (LLM + embeddings) — swappable
- RAGAS (evaluation)
- Arize Phoenix (observability)
- Docker

## Milestones
### Week 1 (Working end-to-end)
- [ ] Ingestion: PDF loader + metadata extraction
- [ ] Chunking: structure-aware + overlap + validation
- [ ] Embeddings + Chroma upsert
- [ ] Retrieval endpoint `/search`
- [ ] RAG endpoint `/ask` with citations

### Week 2 (Production signals)
- [ ] Evaluation harness + golden set
- [ ] Retrieval improvements (hybrid / reranking)
- [ ] Observability (latency/tokens/cost + traces)
- [ ] Security basics (API key, rate limit)
- [ ] Docker deployment + demo

## How to run (coming soon)
- Create `.env` from `.env.example`
- `docker-compose up --build`




# Napoleon Hill RAG (Local)

A minimal Retrieval-Augmented Generation (RAG) app that answers questions grounded in *Grow Rich! With Peace of Mind* by Napoleon Hill.

## How it works
PDF → chunking → embeddings → FAISS vector index → retrieve top-k chunks → LLM answers using ONLY retrieved context (with citations)

## Run locally

### 1) Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt



## Why this project matters
This project demonstrates a complete RAG pipeline:
- document preprocessing
- vector indexing
- similarity retrieval
- grounded generation with citations
- hallucination control

The focus is correctness and explainability rather than UI polish.


## Architecture

PDF  
↓  
Chunking + metadata  
↓  
OpenAI embeddings  
↓  
FAISS vector index  
↓  
Top-k retrieval  
↓  
LLM (grounded prompt)  
↓  
Answer + citations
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
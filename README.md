# RAG API (FastAPI, OpenSearch, S3, DynamoDB, Docker)

A production-style **Retrieval-Augmented Generation (RAG)** system showcasing most requirements in the job description:
- **LLM expertise & APIs**: pluggable providers (OpenAI, Anthropic, Gemini) via a clean async abstraction
- **RAG**: async pipeline with chunking, embeddings, retrieval, prompt assembly, generation, and tracing
- **Vector DB**: OpenSearch kNN index (or local FAISS fallback)
- **ML/DL**: Sentence-Transformers embeddings (PyTorch), optional re-ranker placeholder
- **Frameworks**: Transformers/Sentence-Transformers for embeddings; PyTorch under the hood
- **Backend**: FastAPI w/ typed schemas, error handling, logging, OpenAPI docs
- **Cloud**: LocalStack (S3, DynamoDB) + OpenSearch via Docker Compose
- **Containerization**: Dockerfile & docker-compose for local dev
- **Databases**: OpenSearch (vectors), DynamoDB (doc metadata), S3 (raw documents)
- **Python**: Clean, modular, scalable structure, lintable/testable
- **Async**: httpx, async FastAPI routes/services
- **System design**: Clear components, interfaces, and observability

> ⚠️ This is a **learning project** but looks/feels production-ready for interview demos.

---

## Quickstart

### 0) Prereqs
- Python 3.10+
- Docker & Docker Compose
- (Optional) NVIDIA CUDA if you want GPU for embeddings.

### 1) Clone & install
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # fill in keys if you have them
```

### 2) Start infra (OpenSearch, LocalStack)
```bash
docker compose up -d
# wait ~60s for OpenSearch to become ready
```

### 3) Bootstrap local resources
```bash
bash scripts/bootstrap_local.sh
```

### 4) Ingest sample docs
```bash
python scripts/ingest_docs.py --path data/sample_docs --bucket rag-bucket
```

### 5) Run the API
```bash
uvicorn app.main:app --reload
# Open http://127.0.0.1:8000/docs
```

### 6) Try RAG
`POST /v1/rag/query`
```json
{
  "query": "What services are included in this project?",
  "top_k": 5,
  "provider": "openai",
  "stream": false
}
```

---

## Architecture

```
           +-------------------+
           |   FastAPI (app)   |
           |  /v1/rag/query    |
           +-----+-------+-----+
                 |       |
                 |       +--> LLM Provider (OpenAI/Anthropic/Gemini)
                 |
                 v
        +-------------------+
        |     RAG Service   |
        | chunk -> embed -> |
        | retrieve -> prompt|
        | -> generate       |
        +----+--------+-----+
             |        |
             |        +-> DynamoDB (doc metadata)
             |
             +-> OpenSearch (kNN vectors)
             |
             +-> S3 (raw docs)
```

- **Chunking**: configurable splitter.
- **Embeddings**: Sentence-Transformers (`all-MiniLM-L6-v2` by default).
- **Retrieval**: OpenSearch kNN (or FAISS fallback when OpenSearch is down).
- **Prompting**: simple but clean template with citations.
- **Providers**: async HTTP clients behind a single interface.

---

## Env Vars (.env)

```
# LLM providers
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=

# OpenSearch
OPENSEARCH_HOST=http://localhost:9200
OPENSEARCH_USER=admin
OPENSEARCH_PASS=admin
OPENSEARCH_INDEX=rag-index

# AWS (LocalStack by default)
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
AWS_DEFAULT_REGION=us-east-1
S3_BUCKET=rag-bucket
DYNAMO_TABLE=rag-metadata
AWS_ENDPOINT=http://localhost:4566

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=800
CHUNK_OVERLAP=100
```

---

## API Overview

- `POST /v1/rag/query` — RAG generate
- `POST /v1/rag/ingest` — Ingest a document (upload)
- `GET  /health` — health check

OpenAPI UI at `/docs`.

---

## Testing

```bash
pytest -q
```

---

## Deployment

- **Docker**: Provided `Dockerfile` for API.
- **Kubernetes**: see `deploy/k8s.yaml` for a minimal deployment + service.
- **AWS**: Swap LocalStack endpoints for real AWS, configure IAM for S3 + DynamoDB, and use a managed OpenSearch domain.

---

## Notes for Interview

- Talk through **system trade-offs** (chunk sizes, BM25+ranks, rerankers, caches).
- Show **observability** (`uvicorn` logs), and discuss adding OpenTelemetry / tracing.
- Discuss **safety** (guardrails, PII scrubbing, prompt injection mitigation).
- Discuss **scalability** (async I/O, horizontal API scaling, background workers for ingestion).
- Mention **fallbacks** (OpenSearch → FAISS, LLM round-robin across providers).

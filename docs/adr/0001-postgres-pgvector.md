# 1. PostgreSQL + pgvector for all data and search

**Status:** Accepted

## Context
The service stores clients and documents and must search both: clients by text, documents by meaning.

## Decision
Use one PostgreSQL database with the pgvector extension, for both the relational data and the vector search. Scan vectors exactly; don't add an approximate (ANN) index.

## Alternatives
Elasticsearch/OpenSearch; a separate vector database (Qdrant, Pinecone) next to Postgres.

## Consequences
- A document and its embedding are saved in one transaction, so there's nothing to keep in sync.
- `docker compose up` starts only two containers.
- An exact scan is fast and precise at this size, but slows down at around 100k+ documents. Then add `CREATE INDEX … USING hnsw (embedding vector_cosine_ops)`.
- Move to a dedicated search engine at tens of millions of documents, or when advanced full-text features (BM25 tuning, facets) are needed.

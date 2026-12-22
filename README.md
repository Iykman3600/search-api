# Search API

A FastAPI service for wealth advisors: create clients and their documents, search both with `GET /search`, and ask questions about the documents with `POST /answers`. Clients match on name, email or description. Documents match on meaning (pgvector embeddings). Answers come from a Llama model that reads only the retrieved documents and cites them.

## How it works

```
Add a document                         Ask a question
POST /clients/{id}/documents           POST /answers
        |                                      |
  summarise it                           embed the question
  split it into chunks                         |
  embed the document and chunks          find the closest chunks,
        |                                for one client if asked
        v                                      |
  Postgres + pgvector  <-----------------------+
  clients, documents,                          |
  document_chunks                        Llama answers from those
        ^                                chunks and cites them
        |                                      |
  GET /search                            check every citation
  clients by text,                             |
  documents by meaning                   answer + sources, or
                                         "not enough information"
```

1. **Store.** A new document is saved with a short summary, one embedding for search, and overlapping 200-word chunks with their own embeddings for answers. Everything is saved in one transaction.
2. **Search.** `GET /search` compares the query with client text and document embeddings. It doesn't use the language model.
3. **Retrieve.** `POST /answers` embeds the question and takes the 5 closest chunks above the similarity cutoff. With a `client_id`, the SQL query only reads that client's documents.
4. **Generate.** The chunks go to the Llama model as numbered sources, with instructions to use only those facts and cite them.
5. **Check.** If nothing was retrieved, the model isn't called. An answer with no citation, or one citing a source that wasn't retrieved, is returned as not answered.

`client_id` is a filter, not a permission check: there is no login yet, so use sample data only. A valid citation shows which document was used, not that every word of the answer is right.

| Code | Job |
|---|---|
| `app/routers/` | HTTP endpoints |
| `app/services/` | Search, documents and answers |
| `app/repositories/` | Database queries |
| `app/utils/embeddings.py` | Local embedding model |
| `app/utils/generation.py` | Client for the language model |

## Live demo

The [deployed Search API](http://3.9.174.93/) runs on AWS EC2. Open [Swagger UI](http://3.9.174.93/docs) to try `GET /search`, or use the [OpenAPI schema](http://3.9.174.93/openapi.json) to import the API into Postman.

Try `Avery Demo` for a client match or `proof of address` for a document match. The public demo is read-only and uses synthetic records. Use the local setup below to create clients and documents.

## Start the service

Requires Docker, running (on a Mac, open Docker Desktop first). Build and start Postgres and the API:

```bash
make up
```

Tune search without code changes: the minimum document similarity (default 0.5) and the maximum results of each type (default 10):

```bash
MIN_SIMILARITY=0.45 MAX_RESULTS=20 make up
```

Load sample clients and documents (safe to re-run):

```bash
make seed
```

Stop everything:

```bash
make down
```

## Example searches

With the sample data from `make seed`.

A company name finds the client by email domain: `GET /search?q=NevisWealth`

```json
[
  {
    "type": "client",
    "score": 1.0,
    "client": {
      "id": "4f4c6594-1745-46dd-a5dc-c2e526d1314a",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@neviswealth.com",
      "description": "Senior executive planning for early retirement; prefers low-risk funds.",
      "social_links": ["https://www.linkedin.com/in/johndoe"],
      "created_at": "2026-11-27T19:32:59.666279Z"
    }
  }
]
```

A phrase finds documents by meaning: `GET /search?q=address proof` returns the passport (0.61), water bill (0.54), rental agreement (0.53), utility bill (0.53) and bank statement (0.51). The utility bill result:

```json
{
  "type": "document",
  "score": 0.527,
  "document": {
    "id": "1c9f337d-4f16-491c-a256-c5ed6bf4a622",
    "client_id": "4f4c6594-1745-46dd-a5dc-c2e526d1314a",
    "title": "Utility bill",
    "content": "Electricity bill from City Power for March 2024, issued to John Doe at 12 Lake Road, Zurich. Amount due: CHF 84.20, payable by 30 April.",
    "summary": "Electricity bill from City Power for March 2024, issued to John Doe at 12 Lake Road, Zurich. Amount due: CHF 84.20, payable by 30 April.",
    "created_at": "2026-11-27T19:32:59.698792Z"
  }
}
```

## Ask a question

`POST /answers` answers from the stored documents only, and cites the documents it used. By default the Llama model runs on your machine; it can also be a hosted one.

Start the model next to the API. The first run downloads about 4.6 GB (Ollama and `llama3.2:3b`, 8.4 GB on disk), and answering needs about 4 GB of free memory in Docker:

```bash
make up-llm
make seed
```

Ask across all clients, or add a `client_id` to use only that client's documents:

```bash
curl -s http://localhost:8000/answers \
  -H "Content-Type: application/json" \
  -d '{"question": "How much is the electricity bill, and when is it due?"}'
```

```json
{
  "answered": true,
  "answer": "The electricity bill for John Doe is CHF 84.20, and it is due by 30 April. [1]",
  "citations": [
    {
      "source": 1,
      "document_id": "c2463b4c-d0c7-4872-818a-65afa82a9ac1",
      "client_id": "f044767e-f9a2-4a65-a977-503af5fb9a93",
      "title": "Utility bill",
      "similarity": 0.7845
    }
  ]
}
```

If the documents don't contain the answer, `answered` is `false`. If the model is down or too slow, the response is a 503, and `GET /search` keeps working.

Documents created before this feature have no chunks, so `/answers` can't find them. Add the missing chunks (safe to re-run):

```bash
make backfill
```

Use another model, or any server with an OpenAI-compatible API. Document text is sent to that server:

```bash
LLM_MODEL=llama3.1:8b make up-llm
LLM_BASE_URL=https://llm.example.com/v1 LLM_MODEL=my-model LLM_API_KEY=... make up
```

Other settings: `LLM_TIMEOUT_SECONDS` (default 60) and `MAX_SOURCES`, the number of document chunks given to the model (default 5).

Measure answer quality on the labelled questions in [scripts/answer_questions.py](scripts/answer_questions.py), against the sample data. Results: [docs/answer-evaluation.md](docs/answer-evaluation.md).

```bash
make evaluate
```

## API documentation

[Swagger UI](http://localhost:8000/docs): see every endpoint and try requests (with the service running).

[OpenAPI schema](http://localhost:8000/openapi.json): the raw JSON. In Postman, choose Import → Link and paste this URL to get a ready-made collection.

## Design decisions

Decisions the code doesn't explain on its own, with their trade-offs: [docs/adr/](docs/adr/).

## Make a change

Requires [uv](https://docs.astral.sh/uv/). Start a branch from the latest `main`:

```bash
git checkout main
git pull
git checkout -b my-change
```

Install dependencies:

```bash
make install
```

Start the database. Tests use a separate `search_test` database, created automatically on the first run:

```bash
docker compose up -d db
```

Format the code and auto-fix lint:

```bash
make format
```

Run the unit and integration tests (real Postgres, fake embedding model, about 2 seconds):

```bash
make test
```

Run the system tests: they start a fresh copy of the stack on ports 8001/5433, call it over real HTTP with the real model, then remove it:

```bash
make test-system
```

Run lint, strict type checking, and the unit and integration tests together before you push:

```bash
make check
```

Push the branch and open a pull request into `main`:

```bash
git push -u origin my-change
```

## Dependencies

Add a dependency. This also updates `requirements.txt`, which the Docker image installs from:

```bash
make add pkg=redis
```

Upgrade one or more dependencies to their latest allowed versions:

```bash
make upgrade pkg=fastapi
make upgrade pkg="fastapi sqlalchemy"
```

Upgrade all dependencies:

```bash
make upgrade
```

After editing `pyproject.toml` by hand, rebuild `uv.lock` and `requirements.txt`:

```bash
make lock
```

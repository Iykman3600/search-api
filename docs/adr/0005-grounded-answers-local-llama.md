# 5. Answers: a local Llama model, grounded in retrieved chunks

**Status:** Accepted

## Context
Advisors want an answer to a question, not only a list of documents. A wrong answer about a client's money is worse than no answer, and client documents should not leave our servers by default.

## Decision
- `POST /answers` finds the 5 closest document chunks and gives them to `llama3.2:3b`, running in Ollama next to the API.
- Documents are split into chunks of 200 words with 40 words of overlap, stored in `document_chunks`. bge-small reads at most 512 tokens: 200 words of prose were about 260 tokens, and 200 words of dates and amounts about 450. `GET /search` still uses one embedding per document.
- With a `client_id`, the filter is part of the SQL query, so another client's documents can't reach the prompt.
- Each source carries the client's name, so the model can tell whose passport it is reading.
- The code decides whether a question was answered, not the model. No sources: the model isn't called. No citation, a citation of a source that wasn't retrieved, or a refusal: `answered` is `false` with a fixed text.
- The model is called through the OpenAI-compatible chat completions format, so another model or host is a settings change.
- Ollama is in an optional Compose profile (`make up-llm`), so search alone doesn't need its 6 GB image.

## Alternatives
- A hosted model: better answers and faster, but document text leaves our servers. Needs a data processing agreement first.
- A larger local model (`llama3.1:8b`): likely better with long or conflicting sources, but about twice the memory. Not measured.
- `llama3.2:1b`: smaller, for small servers. Not measured.
- LangChain or LlamaIndex: the whole path is short enough to read in plain code.

## Consequences
- Measured on 39 labelled questions: see [answer-evaluation.md](../answer-evaluation.md). The misses were in retrieval, where the `MIN_SIMILARITY` cutoff dropped the right document. A name in the question doesn't help, because client names aren't in the embedded text.
- A valid citation proves the source was retrieved, not that it supports the sentence. That needs a second check, for example a model that compares the two.
- **Prompt injection is reduced, not solved.** Sources are JSON, so a document can't imitate the prompt's structure, and the rules say to ignore instructions in documents. In a manual test a document could still influence the answer. The model has no tools and can't act, so the risk is a misleading answer: advisors should open the cited document.
- `client_id` is a filter, not a permission check. The API has no login, so anyone who can call it can ask about any client.
- On a CPU an answer takes seconds, and Ollama works through requests one by one. The database connection is released before generation, but each waiting question holds one of the API's 40 worker threads. Heavy use needs a limit on concurrent questions, or async calls.
- `create_all` adds the new table to an existing database, but old documents need `make backfill`. This is the point where [ADR 2](0002-create-all-instead-of-migrations.md) says to switch to Alembic for any further schema change.

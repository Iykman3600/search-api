# 3. Document search: local embedding model with a calibrated cutoff

**Status:** Accepted

## Context
Documents must be found by meaning: `address proof` should return a utility bill.

## Decision
Embed with `BAAI/bge-small-en-v1.5` through fastembed, locally on the CPU. Return documents with cosine similarity of at least `MIN_SIMILARITY = 0.5`.

Four models were compared on 5 queries against 3 address documents and 5 unrelated ones. For `address proof`:

| Model | Size | Utility bill | Passport | Bank statement | Investment policy |
|---|---|---|---|---|---|
| **bge-small-en-v1.5** | 67 MB | **0.532** | 0.622 | 0.516 | 0.489 |
| bge-base-en-v1.5 | 210 MB | 0.396 | 0.452 | 0.413 | 0.320 |
| snowflake-arctic-embed-m | 430 MB | 0.135 | 0.207 | 0.167 | 0.058 |
| mxbai-embed-large-v1 | 640 MB | 0.489 | 0.570 | 0.483 | 0.370 |

Bigger models didn't separate better. 0.5 keeps every address document and drops the investment policy, meeting notes and tax return. The passport and bank statement still pass; a bank statement is a standard proof of address.

## Alternatives
Hosted embeddings (OpenAI, Voyage, Cohere); larger local models.

## Consequences
- No API key and no network at runtime: the model is downloaded into the Docker image at build time.
- The passport ranks above the utility bill: vector-only ranking is imprecise. Hybrid keyword ranking wouldn't help here (the utility bill doesn't contain "address" or "proof"). Three cross-encoder re-rankers were mixed: jina-reranker-v1-tiny put the utility bill above the passport but ranked a water bill first for "tax documents"; the others didn't improve. Next step: a labelled query set with precision@k to compare options, and document types (e.g. `proof_of_address`) set at upload.
- A fixed cutoff depends on the corpus. It's configurable through `MIN_SIMILARITY`.
- Changing the model means re-embedding all documents and re-calibrating the cutoff.

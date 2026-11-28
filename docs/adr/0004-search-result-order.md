# 4. Search ranking: clients first, then documents

**Status:** Accepted

## Context
One search returns both clients and documents, and the two are scored in different ways.

## Decision
- The response is one list: matching clients first, then matching documents. Each item has a `type` (`client` or `document`).
- Clients are found by text: the name, email or description must contain the query. Not by meaning, because a name is either right or wrong ("Doe" should find people called Doe, not similar names).
- A client found by name or email scores 1.0. A client found only in the description scores 0.5. Higher scores are listed first.

Example, searching `NevisWealth`:

| Client | Found in | Score |
|---|---|---|
| John Doe, `john.doe@neviswealth.com` | email | 1.0 |
| Ana Silva, "Referred by a partner at Nevis Wealth." | description | 0.5 |

## Alternatives
Mixing clients and documents by score; two separate lists; searching clients by meaning; fuzzy name matching (`pg_trgm`).

## Consequences
- Client scores are fixed labels; document scores are measured similarity. They mean different things, so the two are never sorted together.
- At most `MAX_RESULTS` (10) clients are returned. If 10 or more match by name or email, description-only matches are left out; showing them would need pagination.
- Descriptions are free text, so searching them by meaning could help later. Names and emails stay on text matching.

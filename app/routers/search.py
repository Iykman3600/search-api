from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import StringConstraints

from app.database import SessionDep
from app.dependencies import SearchServiceDep
from app.schemas import SearchResult

router = APIRouter(tags=["search"])

SearchQuery = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    Query(description="Free text: client name/email/description, or what a document is about."),
]


@router.get(
    "/search",
    description="Matching clients first, then matching documents, each best first and capped at "
    "MAX_RESULTS. Clients match on name, email or description, ignoring case, spaces and "
    "punctuation. Documents match on meaning. No matches return an empty list.",
)
def search(q: SearchQuery, service: SearchServiceDep, session: SessionDep) -> list[SearchResult]:
    return service.search(session, q)

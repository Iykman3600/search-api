"""Ask the labelled questions against the seeded database and the real language model."""

import time
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_engine
from app.dependencies import get_answer_service
from app.models import Client
from app.schemas import Answer
from app.services.answers import AnswerService
from scripts.answer_questions import QUESTIONS, LabelledQuestion


@dataclass(frozen=True)
class Outcome:
    labelled: LabelledQuestion
    retrieved_titles: list[str]
    answer: Answer
    seconds: float

    @property
    def is_answerable(self) -> bool:
        return self.labelled.expected_title is not None

    @property
    def is_retrieved(self) -> bool:
        return self.labelled.expected_title in self.retrieved_titles

    @property
    def is_citation_correct(self) -> bool:
        """Every citation is the expected document."""
        cited_titles = {citation.title for citation in self.answer.citations}
        return cited_titles == {self.labelled.expected_title}

    @property
    def has_expected_text(self) -> bool:
        return self.labelled.expected_text.lower() in self.answer.answer.lower()


def ask(session: Session, service: AnswerService, labelled: LabelledQuestion) -> Outcome:
    client_id = None
    if labelled.client_email is not None:
        find_client = select(Client.id).where(Client.email == labelled.client_email)
        client_id = session.scalars(find_client).one()

    sources = service.retrieve(session, labelled.question, client_id)
    start = time.perf_counter()
    answer = service.answer(session, labelled.question, client_id)
    seconds = time.perf_counter() - start
    return Outcome(labelled, [source.title for source in sources], answer, seconds)


def print_outcome(outcome: Outcome) -> None:
    cited_titles = [citation.title for citation in outcome.answer.citations]
    print(f"Q: {outcome.labelled.question} (client: {outcome.labelled.client_email})")
    print(f"   expected:  {outcome.labelled.expected_title}")
    print(f"   retrieved: {outcome.retrieved_titles}")
    print(f"   cited:     {cited_titles}")
    print(f"   answer:    {outcome.answer.answer} ({outcome.seconds:.1f}s)")


def print_rate(name: str, results: list[bool]) -> None:
    percent = 100 * sum(results) / len(results) if results else 0
    print(f"{name}: {sum(results)}/{len(results)} ({percent:.0f}%)")


def print_summary(outcomes: list[Outcome]) -> None:
    answerable = [o for o in outcomes if o.is_answerable]
    unanswerable = [o for o in outcomes if not o.is_answerable]
    answered = [o for o in answerable if o.answer.answered]
    seconds = sorted(o.seconds for o in outcomes)

    print(f"\nModel: {get_settings().llm_model}, {datetime.now(UTC):%Y-%m-%d}")
    print_rate("Retrieval hit rate", [o.is_retrieved for o in answerable])
    print_rate("Answered when answerable", [o.answer.answered for o in answerable])
    print_rate("Citation correct, of those answered", [o.is_citation_correct for o in answered])
    print_rate(
        "Expected fact in the answer, of those answered", [o.has_expected_text for o in answered]
    )
    print_rate("Correct refusals", [not o.answer.answered for o in unanswerable])
    print(f"Seconds per answer: median {seconds[len(seconds) // 2]:.1f}, max {seconds[-1]:.1f}")


def main() -> None:
    service = get_answer_service()
    outcomes = []
    with Session(get_engine(), expire_on_commit=False) as session:
        for labelled in QUESTIONS:
            outcome = ask(session, service, labelled)
            print_outcome(outcome)
            outcomes.append(outcome)
    print_summary(outcomes)


if __name__ == "__main__":
    main()

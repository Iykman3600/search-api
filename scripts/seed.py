from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.database import get_engine, init_db
from app.dependencies import get_client_service, get_document_service
from app.errors import EmailAlreadyExistsError
from app.schemas import ClientCreate, DocumentCreate
from app.services.clients import ClientService
from app.services.documents import DocumentService


@dataclass(frozen=True)
class SeedClient:
    client: ClientCreate
    documents: list[DocumentCreate]


SEED_DATA = [
    SeedClient(
        ClientCreate(
            first_name="John",
            last_name="Doe",
            email="john.doe@neviswealth.com",
            description="Senior executive planning for early retirement; prefers low-risk funds.",
            social_links=["https://www.linkedin.com/in/johndoe"],
        ),
        [
            DocumentCreate(
                title="Utility bill",
                content="Electricity bill from City Power for March 2024, issued to John Doe at "
                "12 Lake Road, Zurich. Amount due: CHF 84.20, payable by 30 April.",
            ),
            DocumentCreate(
                title="Passport",
                content="Copy of the client's passport, issued 2019, valid until 2029. "
                "Used for identity verification during onboarding.",
            ),
        ],
    ),
    SeedClient(
        ClientCreate(
            first_name="Mary",
            last_name="Smith",
            email="mary.smith@example.com",
            description="Architect relocating from London to Zurich; interested in property.",
        ),
        [
            DocumentCreate(
                title="Rental agreement",
                content="Lease agreement for the apartment at 22 Baker Street, London, between "
                "the landlord and tenant Mary Smith, starting 1 June 2023 for 24 months.",
            ),
            DocumentCreate(
                title="Investment policy statement",
                content="Target allocation 60% equities, 40% bonds. Moderate risk tolerance "
                "with annual rebalancing and a ten-year horizon.",
            ),
        ],
    ),
    SeedClient(
        ClientCreate(
            first_name="Lukas",
            last_name="Meier",
            email="lukas.meier@meier-holding.ch",
            description="Owner of a family business; succession planning in progress.",
        ),
        [
            DocumentCreate(
                title="Bank statement",
                content="Monthly bank statement for October 2024 showing deposits, withdrawals "
                "and a closing balance of CHF 120,500.",
            ),
            DocumentCreate(
                title="Tax return 2023",
                content="Federal tax return with income from salary, dividends and capital "
                "gains. Filed in March 2024.",
            ),
        ],
    ),
    SeedClient(
        ClientCreate(
            first_name="Sofia",
            last_name="Rossi",
            email="sofia.rossi@example.it",
            description="Young entrepreneur focused on sustainable (ESG) investing.",
        ),
        [
            DocumentCreate(
                title="Quarterly review notes",
                content="Notes from the Q3 review meeting. Client wants to increase ESG "
                "exposure and discuss estate planning next year.",
            ),
            DocumentCreate(
                title="Water bill",
                content="Quarterly water and sewage statement for the residence at 4 Rue du Lac, "
                "Geneva, addressed to the account holder.",
            ),
        ],
    ),
    SeedClient(
        ClientCreate(
            first_name="Kenji",
            last_name="Tanaka",
            email="kenji.tanaka@example.jp",
            description="Retired engineer; setting up a trust for his grandchildren.",
        ),
        [
            DocumentCreate(
                title="Trust deed",
                content="Deed establishing a family trust with two grandchildren as "
                "beneficiaries and a corporate trustee.",
            ),
            DocumentCreate(
                title="Risk profile questionnaire",
                content="Completed risk questionnaire. Client is conservative and prioritises "
                "capital preservation over growth.",
            ),
        ],
    ),
]


def seed_client(
    session: Session,
    client_service: ClientService,
    document_service: DocumentService,
    entry: SeedClient,
) -> bool:
    try:
        client = client_service.create(session, entry.client)
    except EmailAlreadyExistsError:
        return False
    for document in entry.documents:
        document_service.create(session, client.id, document)
    return True


def main() -> None:
    init_db()
    with Session(get_engine(), expire_on_commit=False) as session:
        client_service, document_service = get_client_service(), get_document_service()
        created = sum(seed_client(session, client_service, document_service, e) for e in SEED_DATA)
    print(f"Seeded {created} new clients ({len(SEED_DATA) - created} already present).")


if __name__ == "__main__":
    main()

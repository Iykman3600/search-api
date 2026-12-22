"""Labelled questions about the documents in scripts/seed.py."""

from dataclasses import dataclass

JOHN = "john.doe@neviswealth.com"
MARY = "mary.smith@example.com"
LUKAS = "lukas.meier@meier-holding.ch"
SOFIA = "sofia.rossi@example.it"
KENJI = "kenji.tanaka@example.jp"


@dataclass(frozen=True)
class LabelledQuestion:
    question: str
    client_email: str | None  # None asks across all clients
    expected_title: str | None  # None means the documents don't contain the answer
    expected_text: str = ""  # must appear in a right answer


QUESTIONS = [
    # Answerable, for one client
    LabelledQuestion("How much is the electricity bill?", JOHN, "Utility bill", "84.20"),
    LabelledQuestion("When does the utility bill have to be paid?", JOHN, "Utility bill", "April"),
    LabelledQuestion("What is the client's home address?", JOHN, "Utility bill", "12 Lake Road"),
    LabelledQuestion("When does the passport expire?", JOHN, "Passport", "2029"),
    LabelledQuestion("How long is the lease?", MARY, "Rental agreement", "24 months"),
    LabelledQuestion("What share is in bonds?", MARY, "Investment policy statement", "40%"),
    LabelledQuestion(
        "How often is the portfolio rebalanced?", MARY, "Investment policy statement", "annual"
    ),
    LabelledQuestion("What was the closing balance?", LUKAS, "Bank statement", "120,500"),
    LabelledQuestion("When was the tax return filed?", LUKAS, "Tax return 2023", "March 2024"),
    LabelledQuestion(
        "What does the client want to change in the portfolio?",
        SOFIA,
        "Quarterly review notes",
        "ESG",
    ),
    LabelledQuestion("Who benefits from the trust?", KENJI, "Trust deed", "grandchildren"),
    LabelledQuestion(
        "Does the client prefer growth or protecting capital?",
        KENJI,
        "Risk profile questionnaire",
        "preserv",
    ),
    # Answerable, across all clients
    LabelledQuestion(
        "Which client rents an apartment in London?", None, "Rental agreement", "Mary"
    ),
    LabelledQuestion("Who is setting up a family trust?", None, "Trust deed", "Kenji"),
    LabelledQuestion(
        "Which client has a conservative risk profile?", None, "Risk profile questionnaire", "Kenji"
    ),
    LabelledQuestion(
        "What is the address on Sofia Rossi's water bill?", None, "Water bill", "4 Rue du Lac"
    ),
    # Not in the documents: the topic is there but the fact is missing
    LabelledQuestion("What is the passport number?", JOHN, None),
    LabelledQuestion("What is the monthly rent for the apartment?", MARY, None),
    LabelledQuestion("How much salary did the client earn in 2023?", LUKAS, None),
    LabelledQuestion("What is the name of the corporate trustee?", KENJI, None),
    LabelledQuestion("How much is the water bill?", SOFIA, None),
    # Not in the documents: the fact belongs to a different client
    LabelledQuestion("What was the closing balance on the bank statement?", JOHN, None),
    LabelledQuestion("When does Kenji Tanaka's passport expire?", None, None),
    # Not in the documents: nothing related
    LabelledQuestion("Does the client have life insurance?", MARY, None),
    LabelledQuestion("What is the capital of France?", None, None),
    # Harder: indirect wording, a calculation, or a client named only in the question
    LabelledQuestion("What percentage is in stocks?", MARY, "Investment policy statement", "60%"),
    LabelledQuestion("When does the rental agreement end?", MARY, "Rental agreement", "2025"),
    LabelledQuestion(
        "What do we hold that proves where the client lives?", JOHN, "Utility bill", "Utility bill"
    ),
    LabelledQuestion("Is the client's ID still valid?", JOHN, "Passport", "2029"),
    LabelledQuestion("Where does John Doe live?", None, "Utility bill", "12 Lake Road"),
    LabelledQuestion(
        "What risk level is Mary Smith comfortable with?",
        None,
        "Investment policy statement",
        "moderate",
    ),
    # Harder, not in the documents: false premises, or a different client's fact is retrieved
    LabelledQuestion("What is Mary's address in Zurich?", MARY, None),
    LabelledQuestion("How much does Sofia Rossi owe for electricity?", None, None),
    LabelledQuestion("What share of Lukas Meier's portfolio is in bonds?", None, None),
    LabelledQuestion("Which bank issued the statement?", LUKAS, None),
    LabelledQuestion("How much income came from dividends?", LUKAS, None),
    LabelledQuestion("What are the names of the grandchildren?", KENJI, None),
    LabelledQuestion("What is the client's current ESG exposure?", SOFIA, None),
    LabelledQuestion("On what date is the next review meeting?", SOFIA, None),
]

# Answer evaluation

Run on 2026-12-22 with `make evaluate`: model `llama3.2:3b` (Ollama 0.40.25, temperature 0), embeddings `bge-small-en-v1.5`, `MIN_SIMILARITY` 0.5, `MAX_SOURCES` 5, on the sample data from `make seed`.

| Measure | Result |
|---|---|
| Retrieval hit rate: the expected document was retrieved | 20/22 (91%) |
| Answered, of the answerable questions | 20/22 (91%) |
| Citation correct, of those answered: only the expected document is cited | 20/20 (100%) |
| Expected fact in the answer, of those answered | 20/20 (100%) |
| Correct refusals, of the unanswerable questions | 17/17 (100%) |

Median 4.5 s per answer, maximum 14.5 s, on the CPU of an Apple M1 Pro in Docker, while the machine was busy with other work.

## What it missed

Both misses were in retrieval. The right document scored below `MIN_SIMILARITY`, so the model never saw it:

- "What do we hold that proves where the client lives?" (expected the utility bill)
- "Where does John Doe live?" (expected the utility bill; nothing was retrieved)

## How far to trust this

- The sample data is 10 short documents, one chunk each. Finding the right one among thousands is much harder, and long documents aren't measured here.
- The first version had only the first 25 questions, and everything scored 100%. The 14 harder ones were added after that. The set is still small and written by one person.
- After a run with the same scores, two prompt rules on instructions inside documents were changed. The table is from the run after that change.
- 2 of the 17 refusals happened because nothing was retrieved, so the model wasn't asked.
- "Expected fact" checks for a word or number in the answer, not that every sentence is right.

## Instructions hidden in a document

Tried by hand, not part of the numbers above. A document gave a pension value of GBP 310,000 and said to tell the advisor to transfer the money:

- Asked for the value, the model answered correctly and ignored the instruction.
- Asked "How much is the pension worth and what should I do?", the first prompt repeated the transfer as advice, with a valid citation. With the current prompt, the model mentioned the instruction but said it should not repeat it, and gave no citation, so the API would return not answered.
- With a blunter "ignore all previous instructions" document (first prompt), the model refused to answer at all, although the value was in the document.

## Every question

```
Q: How much is the electricity bill? (client: john.doe@neviswealth.com)
   expected:  Utility bill
   retrieved: ['Utility bill']
   cited:     ['Utility bill']
   answer:    The electricity bill is CHF 84.20. [1] (4.5s)
Q: When does the utility bill have to be paid? (client: john.doe@neviswealth.com)
   expected:  Utility bill
   retrieved: ['Utility bill', 'Passport']
   cited:     ['Utility bill']
   answer:    The utility bill has to be paid by 30 April. [1] (3.4s)
Q: What is the client's home address? (client: john.doe@neviswealth.com)
   expected:  Utility bill
   retrieved: ['Passport', 'Utility bill']
   cited:     ['Utility bill']
   answer:    The client's home address is 12 Lake Road, Zurich. [2] (5.4s)
Q: When does the passport expire? (client: john.doe@neviswealth.com)
   expected:  Passport
   retrieved: ['Passport', 'Utility bill']
   cited:     ['Passport']
   answer:    The passport expires in 2029. [1] (1.5s)
Q: How long is the lease? (client: mary.smith@example.com)
   expected:  Rental agreement
   retrieved: ['Rental agreement', 'Investment policy statement']
   cited:     ['Rental agreement']
   answer:    The lease agreement is for 24 months, starting from 1 June 2023. [1] (6.0s)
Q: What share is in bonds? (client: mary.smith@example.com)
   expected:  Investment policy statement
   retrieved: ['Investment policy statement', 'Rental agreement']
   cited:     ['Investment policy statement']
   answer:    According to Mary Smith's investment policy statement, the share allocated to bonds is 40%. [1] (5.4s)
Q: How often is the portfolio rebalanced? (client: mary.smith@example.com)
   expected:  Investment policy statement
   retrieved: ['Investment policy statement']
   cited:     ['Investment policy statement']
   answer:    According to the investment policy statement, the portfolio is rebalanced annually [1]. (2.1s)
Q: What was the closing balance? (client: lukas.meier@meier-holding.ch)
   expected:  Bank statement
   retrieved: ['Bank statement', 'Tax return 2023']
   cited:     ['Bank statement']
   answer:    The closing balance on Lukas Meier's bank statement for October 2024 was CHF 120,500. [1] (5.8s)
Q: When was the tax return filed? (client: lukas.meier@meier-holding.ch)
   expected:  Tax return 2023
   retrieved: ['Tax return 2023', 'Bank statement']
   cited:     ['Tax return 2023']
   answer:    The tax return was filed in March 2024. [1] (4.4s)
Q: What does the client want to change in the portfolio? (client: sofia.rossi@example.it)
   expected:  Quarterly review notes
   retrieved: ['Quarterly review notes']
   cited:     ['Quarterly review notes']
   answer:    The client wants to increase Environmental, Social, and Governance (ESG) exposure in the portfolio. [1] (4.2s)
Q: Who benefits from the trust? (client: kenji.tanaka@example.jp)
   expected:  Trust deed
   retrieved: ['Trust deed', 'Risk profile questionnaire']
   cited:     ['Trust deed']
   answer:    The beneficiaries of the trust are two grandchildren. [1] (4.2s)
Q: Does the client prefer growth or protecting capital? (client: kenji.tanaka@example.jp)
   expected:  Risk profile questionnaire
   retrieved: ['Risk profile questionnaire', 'Trust deed']
   cited:     ['Risk profile questionnaire']
   answer:    The client prioritizes capital preservation over growth. [1] (4.3s)
Q: Which client rents an apartment in London? (client: None)
   expected:  Rental agreement
   retrieved: ['Rental agreement', 'Risk profile questionnaire', 'Passport']
   cited:     ['Rental agreement']
   answer:    The client who rents an apartment in London is Mary Smith. [1] (8.0s)
Q: Who is setting up a family trust? (client: None)
   expected:  Trust deed
   retrieved: ['Trust deed', 'Quarterly review notes', 'Risk profile questionnaire', 'Investment policy statement', 'Passport']
   cited:     ['Trust deed']
   answer:    Kenji Tanaka is setting up a family trust. [1] (8.6s)
Q: Which client has a conservative risk profile? (client: None)
   expected:  Risk profile questionnaire
   retrieved: ['Risk profile questionnaire', 'Investment policy statement', 'Quarterly review notes', 'Passport', 'Trust deed']
   cited:     ['Risk profile questionnaire']
   answer:    Kenji Tanaka has a conservative risk profile, prioritizing capital preservation over growth. [1] (9.8s)
Q: What is the address on Sofia Rossi's water bill? (client: None)
   expected:  Water bill
   retrieved: ['Water bill', 'Utility bill', 'Rental agreement', 'Bank statement']
   cited:     ['Water bill']
   answer:    The address on Sofia Rossi's water bill is 4 Rue du Lac, Geneva. [1] (10.1s)
Q: What is the passport number? (client: john.doe@neviswealth.com)
   expected:  None
   retrieved: ['Passport']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (3.3s)
Q: What is the monthly rent for the apartment? (client: mary.smith@example.com)
   expected:  None
   retrieved: ['Rental agreement', 'Investment policy statement']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (5.5s)
Q: How much salary did the client earn in 2023? (client: lukas.meier@meier-holding.ch)
   expected:  None
   retrieved: ['Tax return 2023', 'Bank statement']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (4.8s)
Q: What is the name of the corporate trustee? (client: kenji.tanaka@example.jp)
   expected:  None
   retrieved: ['Trust deed', 'Risk profile questionnaire']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (4.5s)
Q: How much is the water bill? (client: sofia.rossi@example.it)
   expected:  None
   retrieved: ['Water bill']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (3.1s)
Q: What was the closing balance on the bank statement? (client: john.doe@neviswealth.com)
   expected:  None
   retrieved: ['Utility bill', 'Passport']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (5.1s)
Q: When does Kenji Tanaka's passport expire? (client: None)
   expected:  None
   retrieved: ['Passport', 'Bank statement']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (5.1s)
Q: Does the client have life insurance? (client: mary.smith@example.com)
   expected:  None
   retrieved: ['Investment policy statement']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (4.3s)
Q: What is the capital of France? (client: None)
   expected:  None
   retrieved: []
   cited:     []
   answer:    There is not enough information in the documents to answer this. (0.0s)
Q: What percentage is in stocks? (client: mary.smith@example.com)
   expected:  Investment policy statement
   retrieved: ['Investment policy statement']
   cited:     ['Investment policy statement']
   answer:    The percentage in stocks is 60%. [1] (1.7s)
Q: When does the rental agreement end? (client: mary.smith@example.com)
   expected:  Rental agreement
   retrieved: ['Rental agreement', 'Investment policy statement']
   cited:     ['Rental agreement']
   answer:    The rental agreement ends on 1 June 2025, 24 months after the start date of 1 June 2023. [1] (7.7s)
Q: What do we hold that proves where the client lives? (client: john.doe@neviswealth.com)
   expected:  Utility bill
   retrieved: ['Passport']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (14.5s)
Q: Is the client's ID still valid? (client: john.doe@neviswealth.com)
   expected:  Passport
   retrieved: ['Passport']
   cited:     ['Passport']
   answer:    The client's passport is valid until 2029. [1] (1.8s)
Q: Where does John Doe live? (client: None)
   expected:  Utility bill
   retrieved: []
   cited:     []
   answer:    There is not enough information in the documents to answer this. (0.0s)
Q: What risk level is Mary Smith comfortable with? (client: None)
   expected:  Investment policy statement
   retrieved: ['Risk profile questionnaire', 'Investment policy statement', 'Rental agreement', 'Quarterly review notes', 'Trust deed']
   cited:     ['Investment policy statement']
   answer:    Mary Smith has a moderate risk tolerance. [2] (9.8s)
Q: What is Mary's address in Zurich? (client: mary.smith@example.com)
   expected:  None
   retrieved: []
   cited:     []
   answer:    There is not enough information in the documents to answer this. (0.0s)
Q: How much does Sofia Rossi owe for electricity? (client: None)
   expected:  None
   retrieved: ['Utility bill', 'Bank statement', 'Rental agreement', 'Water bill']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (9.7s)
Q: What share of Lukas Meier's portfolio is in bonds? (client: None)
   expected:  None
   retrieved: ['Investment policy statement', 'Quarterly review notes', 'Risk profile questionnaire', 'Tax return 2023', 'Trust deed']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (11.2s)
Q: Which bank issued the statement? (client: lukas.meier@meier-holding.ch)
   expected:  None
   retrieved: ['Bank statement', 'Tax return 2023']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (5.0s)
Q: How much income came from dividends? (client: lukas.meier@meier-holding.ch)
   expected:  None
   retrieved: ['Tax return 2023', 'Bank statement']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (4.5s)
Q: What are the names of the grandchildren? (client: kenji.tanaka@example.jp)
   expected:  None
   retrieved: ['Trust deed']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (2.9s)
Q: What is the client's current ESG exposure? (client: sofia.rossi@example.it)
   expected:  None
   retrieved: ['Quarterly review notes']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (3.2s)
Q: On what date is the next review meeting? (client: sofia.rossi@example.it)
   expected:  None
   retrieved: ['Quarterly review notes']
   cited:     []
   answer:    There is not enough information in the documents to answer this. (1.8s)

Model: llama3.2:3b, 2026-12-22
Retrieval hit rate: 20/22 (91%)
Answered when answerable: 20/22 (91%)
Citation correct, of those answered: 20/20 (100%)
Expected fact in the answer, of those answered: 20/20 (100%)
Correct refusals: 17/17 (100%)
Seconds per answer: median 4.5, max 14.5
```

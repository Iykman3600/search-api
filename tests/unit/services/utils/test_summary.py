from app.services.utils.summary import MAX_CHARS, summarize


def test_short_text_is_returned_unchanged() -> None:
    assert summarize("Passport copy.") == "Passport copy."


def test_keeps_only_the_first_two_sentences() -> None:
    text = "First sentence. Second one! Third? Fourth."

    assert summarize(text) == "First sentence. Second one!"


def test_collapses_whitespace_and_newlines() -> None:
    assert summarize("Line one\n\n  continues   here.") == "Line one continues here."


def test_long_text_without_sentence_breaks_is_truncated_on_a_word() -> None:
    summary = summarize("word " * 200)

    assert len(summary) <= MAX_CHARS + 1
    assert summary.endswith("word…")

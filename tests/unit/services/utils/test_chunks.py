from itertools import pairwise

from app.services.utils.chunks import CHUNK_WORDS, OVERLAP_WORDS, split_into_chunks


def numbered_words(count: int) -> list[str]:
    return [f"word{number}" for number in range(count)]


def test_short_text_is_one_chunk() -> None:
    assert split_into_chunks("Electricity bill\n for March.") == ["Electricity bill for March."]


def test_text_of_exactly_one_chunk_is_not_split() -> None:
    assert len(split_into_chunks(" ".join(numbered_words(CHUNK_WORDS)))) == 1


def test_chunks_overlap_and_cover_every_word() -> None:
    words = numbered_words(CHUNK_WORDS * 3)

    chunks = [chunk.split() for chunk in split_into_chunks(" ".join(words))]

    for previous, current in pairwise(chunks):
        assert previous[-OVERLAP_WORDS:] == current[:OVERLAP_WORDS]
    assert all(len(chunk) <= CHUNK_WORDS for chunk in chunks)
    assert {word for chunk in chunks for word in chunk} == set(words)


def test_blank_text_has_no_chunks() -> None:
    assert split_into_chunks("  ") == []

CHUNK_WORDS = 200
OVERLAP_WORDS = 40


def split_into_chunks(text: str) -> list[str]:
    """Split text into overlapping pieces, small enough for the embedding model to read whole."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + CHUNK_WORDS
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = end - OVERLAP_WORDS
    return chunks

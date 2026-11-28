import re

MAX_SENTENCES = 2
MAX_CHARS = 300

_SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+")


def summarize(text: str) -> str:
    sentences = _SENTENCE_BOUNDARY.split(_collapse_whitespace(text))
    return _truncate(" ".join(sentences[:MAX_SENTENCES]), MAX_CHARS)


def _collapse_whitespace(text: str) -> str:
    return " ".join(text.split())


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:") + "…"

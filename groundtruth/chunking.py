"""Chunking strategies. Each returns [start, end) spans over the cleaned text."""

import math
import re
from collections.abc import Callable
from itertools import pairwise

from groundtruth.clause_map import Span, blocks

# Headings that start a new section. Bullets are not headings: they stay inside their section.
HEADINGS = {
    "ifab": re.compile(r"\d+\.\s|Law\s+\d+"),
    "fiba": re.compile(r"(?:[A-Z]\.)?\d+(?:\.\d+)+\s|Article\s+\d+|RULE\s"),
}
SENTENCE_END = re.compile(r"(?<=[.!?:])\s+")
# Units compared by the semantic chunker. A "." after a digit ("7. The ball") does not end one.
UNIT_BREAK = re.compile(r"\n|(?<=[!?:])\s+|(?<=\.)(?<!\d\.)\s+")

Embedder = Callable[[list[str]], list[list[float]]]


def fixed_chunks(text: str, size: int, overlap: int) -> list[Span]:
    """Fixed-size windows of `size` characters; neighbours share `overlap` characters.

    The last window ends exactly at the end of the text, so it may be shorter.
    """
    if size <= 0:
        raise ValueError(f"size must be positive, got {size}")
    if not 0 <= overlap < size:
        raise ValueError(f"overlap must be in [0, size), got {overlap} for size {size}")

    n = len(text)
    if n == 0:
        return []

    stride = size - overlap
    spans: list[Span] = []
    start = 0
    while True:
        end = min(start + size, n)
        spans.append((start, end))
        if end == n:
            break
        start += stride
    return spans


def sections(text: str, source: str) -> list[Span]:
    """Split the text at heading blocks. Text before the first heading is a section too."""
    heading = HEADINGS[source]
    result: list[Span] = []
    for start, line in blocks(text):
        if not line:
            continue
        end = start + len(line)
        if result and not heading.match(line):
            result[-1] = (result[-1][0], end)  # continuation of the current section
        else:
            result.append((start, end))
    return result


def _pack(pieces: list[Span], max_size: int) -> list[Span]:
    """Greedily merge neighbouring pieces while the merged span stays within max_size."""
    packed: list[Span] = []
    for start, end in pieces:
        if packed and end - packed[-1][0] <= max_size:
            packed[-1] = (packed[-1][0], end)
        else:
            packed.append((start, end))
    return packed


def _split(text: str, span: Span, max_size: int, level: int = 0) -> list[Span]:
    """Recursive split of one span: lines, then sentences, then fixed windows."""
    start, end = span
    if end - start <= max_size:
        return [span]

    piece = text[start:end]
    if level == 0:
        separator = re.compile(r"\n")
    elif level == 1:
        separator = SENTENCE_END
    else:
        return [(start + a, start + b) for a, b in fixed_chunks(piece, max_size, 0)]

    pieces: list[Span] = []
    cursor = 0
    for match in separator.finditer(piece):
        pieces.append((start + cursor, start + match.start()))
        cursor = match.end()
    pieces.append((start + cursor, end))

    result: list[Span] = []
    for sub in pieces:
        if sub[1] > sub[0]:
            result.extend(_split(text, sub, max_size, level + 1))
    return _pack(result, max_size)


def structure_chunks(text: str, source: str, max_size: int) -> list[Span]:
    """One chunk per section; sections longer than max_size are split recursively.

    Sections are never merged with each other, so a chunk never crosses a heading.
    """
    if max_size <= 0:
        raise ValueError(f"max_size must be positive, got {max_size}")
    if source not in HEADINGS:
        raise ValueError(f"unknown source: {source!r}")

    spans: list[Span] = []
    for section in sections(text, source):
        spans.extend(_split(text, section, max_size))
    return spans


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    return dot / (math.hypot(*a) * math.hypot(*b))


def _units(text: str) -> list[Span]:
    spans: list[Span] = []
    cursor = 0
    for match in UNIT_BREAK.finditer(text):
        spans.append((cursor, match.start()))
        cursor = match.end()
    spans.append((cursor, len(text)))
    return [(a, b) for a, b in spans if text[a:b].strip()]


def semantic_chunks(
    text: str, embed: Embedder, max_size: int, cut_fraction: float = 0.2
) -> list[Span]:
    """Cut between the neighbouring units whose embeddings are least similar.

    `cut_fraction` of all unit boundaries become cuts, so the threshold follows the
    document's own score distribution. Chunks longer than max_size are split further.
    """
    if max_size <= 0:
        raise ValueError(f"max_size must be positive, got {max_size}")
    if not 0 <= cut_fraction <= 1:
        raise ValueError(f"cut_fraction must be in [0, 1], got {cut_fraction}")

    units = _units(text)
    if not units:
        return []
    vectors = embed([text[a:b] for a, b in units])
    similarity = [_cosine(a, b) for a, b in pairwise(vectors)]
    lowest = sorted(range(len(similarity)), key=similarity.__getitem__)
    cuts = set(lowest[: round(len(similarity) * cut_fraction)])

    groups = [units[0]]
    for i, (start, end) in enumerate(units[1:]):
        if i in cuts:
            groups.append((start, end))
        else:
            groups[-1] = (groups[-1][0], end)

    return [span for group in groups for span in _split(text, group, max_size)]

"""Chunking strategies. Each returns [start, end) spans over the cleaned text."""

from groundtruth.clause_map import Span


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

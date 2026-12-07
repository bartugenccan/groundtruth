"""Matching retrieved chunks to golden-set clauses (full coverage by several chunks)."""

from groundtruth.clause_map import Span


def completion_rank(text: str, clause: Span, ranked_chunks: list[Span]) -> int | None:
    """1-based rank of the chunk that completes the clause, None if it never completes.

    Whitespace is ignored: chunkers drop the newlines between sections.
    """
    missing = {i for i in range(*clause) if not text[i].isspace()}
    for rank, (start, end) in enumerate(ranked_chunks, start=1):
        missing -= set(range(start, end))
        if not missing:
            return rank
    return None

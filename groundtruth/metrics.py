"""Retrieval metrics over completion ranks.

`ranks` has one entry per relevant label: the 1-based rank at which the label was completed,
or None if it never was (see matching.completion_rank). Two labels may share a rank.
"""

import math

Ranks = list[int | None]


def _hits(ranks: Ranks, k: int) -> list[int]:
    if not ranks:
        raise ValueError("ranks cannot be empty: the question has no relevant label")
    if k <= 0:
        raise ValueError("k cannot be zero or below zero")
    return [r for r in ranks if r is not None and r <= k]


def recall_at_k(ranks: Ranks, k: int) -> float:
    return len(_hits(ranks, k)) / len(ranks)


def reciprocal_rank(ranks: Ranks, k: int) -> float:
    hits = _hits(ranks, k)
    return 1 / min(hits) if hits else 0.0


def ndcg_at_k(ranks: Ranks, k: int) -> float:
    # The ideal puts every label at rank 1 (one chunk can complete several), so IDCG is the
    # label count. Labels in separate chunks therefore cannot reach 1.0.
    dcg = sum(1 / math.log2(r + 1) for r in _hits(ranks, k))
    return dcg / len(ranks)

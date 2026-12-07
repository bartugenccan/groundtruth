"""Dense retrieval: rank chunk vectors by similarity to a query vector."""

from groundtruth.embed import cosine


def top_k(query: list[float], vectors: list[list[float]], k: int) -> list[int]:
    """Indices of the k vectors most similar to the query, most similar first."""
    # TODO 1: k <= 0 ise ValueError
    if k <= 0:
        raise ValueError("k can't be lower than 0")
    # TODO 2: her vektör için query ile skor hesapla
    scores = [cosine(query, v) for v in vectors]
    # TODO 3: indeksleri skora göre büyükten küçüğe sırala
    indexes = range(len(scores))
    ordered_indexes = sorted(indexes, key=lambda i: scores[i], reverse=True)
    # TODO 4: ilk k indeksi döndür
    return ordered_indexes[:k]

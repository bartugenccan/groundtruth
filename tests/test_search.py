import pytest

from groundtruth.search import top_k

QUERY = [1.0, 0.0]
VECTORS = [[0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]  # cosine: 0.0, 1.0, 0.71


def test_most_similar_first():
    assert top_k(QUERY, VECTORS, 3) == [1, 2, 0]


def test_only_k_results():
    assert top_k(QUERY, VECTORS, 2) == [1, 2]


def test_k_larger_than_list():
    assert top_k(QUERY, VECTORS, 10) == [1, 2, 0]


@pytest.mark.parametrize("k", [0, -1])
def test_rejects_non_positive_k(k):
    with pytest.raises(ValueError):
        top_k(QUERY, VECTORS, k)

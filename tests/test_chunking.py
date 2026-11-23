from itertools import pairwise

import pytest

from groundtruth.chunking import fixed_chunks


def test_fixed_chunks_with_overlap():
    # Isınma örneği: stride = 400 - 100 = 300
    assert fixed_chunks("x" * 1000, size=400, overlap=100) == [
        (0, 400),
        (300, 700),
        (600, 1000),
    ]


def test_fixed_chunks_without_overlap_last_chunk_is_shorter():
    assert fixed_chunks("x" * 1000, size=400, overlap=0) == [
        (0, 400),
        (400, 800),
        (800, 1000),
    ]


def test_fixed_chunks_text_shorter_than_size():
    assert fixed_chunks("x" * 50, size=400, overlap=100) == [(0, 50)]


def test_fixed_chunks_empty_text():
    assert fixed_chunks("", size=400, overlap=100) == []


@pytest.mark.parametrize("size, overlap", [(400, 400), (400, 500), (400, -1), (0, 0)])
def test_fixed_chunks_rejects_invalid_parameters(size, overlap):
    with pytest.raises(ValueError):
        fixed_chunks("x" * 1000, size=size, overlap=overlap)


@pytest.mark.parametrize(
    "n, size, overlap", [(1000, 400, 100), (1234, 500, 50), (7, 3, 2)]
)
def test_fixed_chunks_cover_the_whole_text_in_order(n, size, overlap):
    # Değişmez: ilk chunk 0'dan başlar, son chunk n'de biter, aralarda boşluk kalmaz.
    spans = fixed_chunks("x" * n, size=size, overlap=overlap)

    assert spans[0][0] == 0
    assert spans[-1][1] == n
    assert all(end - start <= size for start, end in spans)
    assert all(next_start <= end for (_, end), (next_start, _) in pairwise(spans))

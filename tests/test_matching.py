import pytest

from groundtruth.matching import completion_rank


@pytest.mark.parametrize(
    "chunks, expected",
    [
        ([(600, 900), (0, 250), (200, 350), (900, 1200), (300, 600)], 5),
        ([(300, 600), (0, 150), (150, 300)], 3),
        ([(0, 500)], 1),
        ([(0, 250), (300, 600)], None),  # ortada boşluk
        ([(0, 399)], None),  # end dahil değil: 399. karakter eksik
        ([], None),
    ],
)
def test_completion_rank(chunks, expected):
    assert completion_rank("x" * 1200, (100, 400), chunks) == expected


def test_whitespace_between_chunks_is_not_required():
    text = "41.1 Aaa\n41.1.1 Bbb"
    assert completion_rank(text, (0, len(text)), [(0, 8), (9, 19)]) == 2
    assert completion_rank(text, (0, len(text)), [(9, 19)]) is None

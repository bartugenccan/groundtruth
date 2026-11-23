from itertools import pairwise

import pytest

from groundtruth.chunking import fixed_chunks, sections, structure_chunks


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


FIBA_TEXT = (
    "Article 8 Playing time\n"
    "8.1 The game shall consist of 4 quarters of 10 minutes each.\n"
    "8.2 There shall be intervals of play of 2 minutes.\n"
    "• between the first and second quarter"
)


def test_sections_split_at_headings_and_keep_bullets_inside():
    spans = sections(FIBA_TEXT, "fiba")
    assert [FIBA_TEXT[a:b] for a, b in spans] == [
        "Article 8 Playing time",
        "8.1 The game shall consist of 4 quarters of 10 minutes each.",
        (
            "8.2 There shall be intervals of play of 2 minutes.\n"
            "• between the first and second quarter"
        ),
    ]


def test_structure_chunks_one_chunk_per_short_section():
    assert structure_chunks(FIBA_TEXT, "fiba", max_size=500) == sections(
        FIBA_TEXT, "fiba"
    )


def test_structure_chunks_long_section_splits_at_lines_then_sentences():
    text = (
        "4. Disciplinary action First sentence here. Second sentence here.\n"
        "• a bullet line\n"
        "• another bullet line"
    )
    spans = structure_chunks(text, "ifab", max_size=45)
    pieces = [text[a:b] for a, b in spans]

    assert all(len(p) <= 45 for p in pieces)
    assert pieces == [
        "4. Disciplinary action First sentence here.",
        # Pieces are packed greedily: the second sentence and the next line fit in 45.
        "Second sentence here.\n• a bullet line",
        "• another bullet line",
    ]


def test_structure_chunks_falls_back_to_fixed_windows_for_one_long_sentence():
    text = "1. " + "x" * 100
    spans = structure_chunks(text, "ifab", max_size=40)
    assert all(b - a <= 40 for a, b in spans)
    assert spans[0][0] == 0 and spans[-1][1] == len(text)


def test_structure_chunks_never_cross_a_heading():
    text = "1. Short.\n2. Also short."
    assert [text[a:b] for a, b in structure_chunks(text, "ifab", max_size=1000)] == [
        "1. Short.",
        "2. Also short.",
    ]

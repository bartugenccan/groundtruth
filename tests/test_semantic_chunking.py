import pytest

from groundtruth.chunking import semantic_chunks

TEXT = "Ball one. Ball two.\nTeam one. Team two."


def fake_embed(texts):
    return [[1.0, 0.1] if t.startswith("Ball") else [0.1, 1.0] for t in texts]


def chunk_texts(text, **kwargs):
    return [text[a:b] for a, b in semantic_chunks(text, fake_embed, **kwargs)]


def test_cuts_where_the_topic_changes():
    assert chunk_texts(TEXT, max_size=500, cut_fraction=0.34) == [
        "Ball one. Ball two.",
        "Team one. Team two.",
    ]


def test_no_cuts_still_respects_max_size():
    chunks = chunk_texts(TEXT, max_size=20, cut_fraction=0.0)
    assert all(len(c) <= 20 for c in chunks)
    assert "".join(chunks).replace(" ", "") == TEXT.replace(" ", "").replace("\n", "")


def test_section_number_is_not_its_own_unit():
    assert chunk_texts("7. Ball here.", max_size=500, cut_fraction=1.0) == ["7. Ball here."]


def test_empty_text():
    assert semantic_chunks("  \n ", fake_embed, max_size=500) == []


@pytest.mark.parametrize("kwargs", [{"max_size": 0}, {"max_size": 10, "cut_fraction": 1.5}])
def test_invalid_arguments(kwargs):
    with pytest.raises(ValueError):
        semantic_chunks(TEXT, fake_embed, **kwargs)

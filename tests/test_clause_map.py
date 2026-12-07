import json
from pathlib import Path

import pytest

from groundtruth import clause_map
from groundtruth.clause_map import (
    blocks,
    build_clause_map,
    fiba_clause_map,
    ifab_clause_map,
    ifab_page_laws,
)
from groundtruth.corpus import PDFS, load
from groundtruth.extract import join_pages

GOLDEN = Path(__file__).resolve().parent.parent / "golden" / "v1.jsonl"


def text_of(spans, text, address):
    start, end = spans[address]
    return text[start:end]


def test_blocks_offsets_point_to_lines():
    text = "ab\ncde\nf"
    assert blocks(text) == [(0, "ab"), (3, "cde"), (7, "f")]


def test_ifab_page_laws_carries_one_page_only():
    pages = [
        "cover",
        "Laws of the Game 2026/27  |  Law 7  |  The Duration",
        "no header, continues Law 7",
        "Laws of the Game 2026/27  |  Law 8  |  The Start",
        "no header",
        "VAR protocol, two pages after the last header",
    ]
    assert ifab_page_laws(pages) == [None, 7, 7, 8, 8, None]


def test_ifab_sections_follow_page_law_not_cover_label():
    # As in the PDF: sections 7.1-7.2 come before the "Law 7" cover label,
    # section 2 continues on the next page, then Law 8 starts.
    pages = [
        (
            "1. Periods of play A match lasts 45 minutes.\n"
            "2. Half-time interval Players get 15 minutes.\n"
            "Law 7 The Duration of the Match"
        ),
        "The fourth official shows the added time.",
        "Law 8 The Start\n1. Kick-off A kick-off starts both halves.",
    ]
    text, page_starts = join_pages(pages)
    spans = ifab_clause_map(text, page_starts, [7, 7, 8])

    assert (
        text_of(spans, text, "IFAB:7.1")
        == "1. Periods of play A match lasts 45 minutes."
    )
    assert text_of(spans, text, "IFAB:7.2") == (
        "2. Half-time interval Players get 15 minutes.\n"
        "Law 7 The Duration of the Match\n"
        "The fourth official shows the added time."
    )
    assert text_of(spans, text, "IFAB:8") == "Law 8 The Start"
    assert (
        text_of(spans, text, "IFAB:8.1") == "1. Kick-off A kick-off starts both halves."
    )
    assert "IFAB:7" not in spans  # Law 7 has no text before its section 1


def test_ifab_duplicate_section_is_an_error():
    text, page_starts = join_pages(["1. A\n1. B"])
    with pytest.raises(ValueError):
        ifab_clause_map(text, page_starts, [3])


def test_fiba_clause_contains_children_and_stops_at_sibling():
    text = (
        "Article 41 Team fouls\n"
        "41.1 Definition\n"
        "41.1.1 A team foul is a personal foul.\n"
        "• bullet inside 41.1.1\n"
        "41.2 Rule\n"
        "41.2.1 After 4 team fouls, free throws.\n"
        "Article 42 Special situations\n"
        "42.1 Definition"
    )
    spans = fiba_clause_map(text)

    assert text_of(spans, text, "FIBA:41.1") == (
        "41.1 Definition\n41.1.1 A team foul is a personal foul.\n• bullet inside 41.1.1"
    )
    assert text_of(spans, text, "FIBA:41.1.1") == (
        "41.1.1 A team foul is a personal foul.\n• bullet inside 41.1.1"
    )
    # The next Article ends the clause, even though 42 is not a clause number.
    assert text_of(spans, text, "FIBA:41.2") == (
        "41.2 Rule\n41.2.1 After 4 team fouls, free throws."
    )


def test_fiba_prefix_is_not_a_child():
    # "8.10" starts with "8.1" as a string but is a sibling, not a child.
    text = "8.1 Four quarters.\n8.10 Overtime."
    assert text_of(fiba_clause_map(text), text, "FIBA:8.1") == "8.1 Four quarters."


@pytest.mark.skipif(
    not all(p.exists() for p in PDFS.values()),
    reason="copyrighted PDFs are local only (corpus/raw/)",
)
def test_every_golden_label_is_in_the_real_clause_map():
    maps = {source: build_clause_map(load(source)) for source in PDFS}
    labels = {
        label
        for line in GOLDEN.read_text().splitlines()
        for label in json.loads(line)["labels"]
    }
    missing = sorted(
        label for label in labels if label not in maps[label.split(":")[0].lower()]
    )
    assert missing == []


def test_subsections_run_from_heading_to_next_heading(monkeypatch):
    monkeypatch.setattr(clause_map, "SUBSECTIONS", {"X:1/b": ("X:1", "Beta", "Gamma")})
    text = "Alpha one. Beta two. Gamma three."
    a, b = clause_map.subsection_spans(text, {"X:1": (0, len(text))})["X:1/b"]
    assert text[a:b] == "Beta two."


def test_missing_subsection_heading_fails(monkeypatch):
    monkeypatch.setattr(clause_map, "SUBSECTIONS", {"X:1/b": ("X:1", "Delta", "Gamma")})
    with pytest.raises(ValueError):
        clause_map.subsection_spans("Alpha Gamma", {"X:1": (0, 11)})

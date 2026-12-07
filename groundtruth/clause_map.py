"""Clause map: golden-set address ("IFAB:7.1", "FIBA:41.1") -> [start, end) in the cleaned text.

IFAB: the Law a block belongs to comes from the running header of its page, not from the
"Law N" cover label, because pypdf reads the cover label after the page body
(e.g. sections 7.1-7.3 come before "Law 7" in the text).
FIBA: clause numbers are hierarchical, so a clause ends at the next clause that is not
one of its children ("41.1" contains "41.1.1" and ends at "41.2").
"""

import bisect
import re

from groundtruth.corpus import Document

Span = tuple[int, int]

IFAB_PAGE_LAW = re.compile(r"Laws of the Game 2026/27\s*\|\s*Law (\d+)\s*\|")
IFAB_SECTION = re.compile(r"(\d+)\.\s")
FIBA_CLAUSE = re.compile(r"(\d+(?:\.\d+)+)\s")
FIBA_BOUNDARY = re.compile(r"Article\s+\d+|RULE\s|[A-Z]\.\d+(?:\.\d+)*\s")


# Sub-clause labels for sections too long to ever complete in the top 10 (golden v2).
# address -> (parent address, heading that starts it, heading that follows it)
SUBSECTIONS = {
    "IFAB:12.4/celebration": (
        "IFAB:12.4",
        "Celebration of a goal",
        "Delaying the restart of play Referees",
    ),
    "IFAB:12.4/sending-off": (
        "IFAB:12.4",
        "Sending-off offences A player",
        "Denying a goal or an obvious goal-scoring opportunity (DOGSO)",
    ),
}


def blocks(text: str) -> list[tuple[int, str]]:
    """Every line of the cleaned text with its start offset."""
    result = []
    pos = 0
    for line in text.split("\n"):
        result.append((pos, line))
        pos += len(line) + 1
    return result


def ifab_page_laws(raw_pages: list[str]) -> list[int | None]:
    """Law number of each page, read from the running header before cleaning removes it.

    About every other page has no header; such a page continues the previous page's Law,
    but only for one page, so the parts after Law 17 (VAR protocol etc.) stay unassigned.
    """
    laws: list[int | None] = []
    for i, page in enumerate(raw_pages):
        match = IFAB_PAGE_LAW.search(page)
        if match:
            laws.append(int(match.group(1)))
        elif i > 0 and IFAB_PAGE_LAW.search(raw_pages[i - 1]):
            laws.append(laws[-1])
        else:
            laws.append(None)
    return laws


def _add(spans: dict[str, Span], address: str, span: Span) -> None:
    if address in spans:
        raise ValueError(f"duplicate address {address}: the structure was misread")
    spans[address] = span


def ifab_clause_map(
    text: str, page_starts: list[int], page_laws: list[int | None]
) -> dict[str, Span]:
    """Sections "IFAB:N.K" and preambles "IFAB:N" (text of Law N before its section 1)."""
    tagged = []  # (start, line, law, section number or None)
    for start, line in blocks(text):
        page = bisect.bisect_right(page_starts, start) - 1
        law = page_laws[page]
        section = IFAB_SECTION.match(line)
        tagged.append((start, line, law, int(section.group(1)) if section else None))

    spans: dict[str, Span] = {}
    for i, (start, line, law, section) in enumerate(tagged):
        if law is None:
            continue
        starts_section = section is not None
        starts_preamble = section is None and (i == 0 or tagged[i - 1][2] != law)
        if not (starts_section or starts_preamble):
            continue

        # Extend over following blocks of the same Law until the next section starts.
        end = start + len(line)
        for next_start, next_line, next_law, next_section in tagged[i + 1 :]:
            if next_law != law or next_section is not None:
                break
            end = next_start + len(next_line)

        address = f"IFAB:{law}.{section}" if starts_section else f"IFAB:{law}"
        _add(spans, address, (start, end))
    return spans


def fiba_clause_map(text: str) -> dict[str, Span]:
    """Clauses "FIBA:41.1", "FIBA:16.2.1": each runs until the next clause outside it."""
    all_blocks = blocks(text)
    spans: dict[str, Span] = {}
    for i, (start, line) in enumerate(all_blocks):
        clause = FIBA_CLAUSE.match(line)
        if not clause:
            continue
        number = clause.group(1)

        end = start + len(line)
        for next_start, next_line in all_blocks[i + 1 :]:
            if FIBA_BOUNDARY.match(next_line):
                break
            next_clause = FIBA_CLAUSE.match(next_line)
            if next_clause and not next_clause.group(1).startswith(number + "."):
                break
            end = next_start + len(next_line)

        _add(spans, f"FIBA:{number}", (start, end))
    return spans


def subsection_spans(text: str, spans: dict[str, Span]) -> dict[str, Span]:
    """Spans of SUBSECTIONS inside their parent clause; fails if a heading is not found."""
    result = {}
    for address, (parent, first, following) in SUBSECTIONS.items():
        low, high = spans[parent]
        start = text.index(first, low, high)
        end = text.index(following, start, high)
        result[address] = (start, start + len(text[start:end].rstrip()))
    return result


def build_clause_map(doc: Document) -> dict[str, Span]:
    if doc.source == "ifab":
        spans = ifab_clause_map(doc.text, doc.page_starts, ifab_page_laws(doc.raw_pages))
        return spans | subsection_spans(doc.text, spans)
    if doc.source == "fiba":
        return fiba_clause_map(doc.text)
    raise ValueError(f"unknown source: {doc.source!r}")

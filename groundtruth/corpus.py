"""Load a rulebook as cleaned text. Everything downstream (clause map, chunks) uses this text."""

from dataclasses import dataclass
from pathlib import Path

from groundtruth.clean import clean_page
from groundtruth.extract import extract_pages, join_pages

RAW_DIR = Path(__file__).resolve().parent.parent / "corpus" / "raw"
PDFS = {
    "ifab": RAW_DIR / "ifab-laws-2026-27.pdf",
    "fiba": RAW_DIR / "fiba-rules-2026-v1-1.pdf",
}


@dataclass(frozen=True)
class Document:
    source: str  # "ifab" or "fiba"
    raw_pages: list[str]  # pypdf output, before cleaning
    text: str  # cleaned pages joined with "\n"
    page_starts: list[int]  # offset of each page in `text`


def load(source: str) -> Document:
    raw_pages = extract_pages(PDFS[source])
    text, page_starts = join_pages([clean_page(p, source) for p in raw_pages])
    return Document(source, raw_pages, text, page_starts)

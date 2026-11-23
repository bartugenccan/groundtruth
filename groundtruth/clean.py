"""Per-page cleaning for the IFAB and FIBA rulebook PDFs.

Rules run in a fixed order: line-based rules first, joining last, because
joining destroys the line boundaries the earlier rules rely on.
The clause map and the chunks must both be built from this cleaned text.
"""

import re
import unicodedata

# A line that starts a new block: joining must stop before it.
BLOCK_START = re.compile(
    r"""
    ^(?:
        [•▬]                         # bullets (IFAB •, FIBA ▬)
      | \d+\.\s                      # IFAB section: "1. Periods of play"
      | (?:[A-Z]\.)?\d+(?:\.\d+)+\s  # FIBA clause: "15.1.3 ", "B.1.2 "
      | Article\s+\d+                # FIBA article heading
      | RULE\s                       # FIBA rule heading
      | Law$                         # IFAB Law cover: "Law" then the number
    )
    """,
    re.VERBOSE,
)

# The page number is sometimes glued to the front: "104 Laws of the Game 2026/27 | Law 10 ..."
IFAB_HEADER = re.compile(r"^(?:\d+\s+)?Laws of the Game 2026/27")
FIBA_HEADER = re.compile(r"Page \d+ of \d+")
TOC_LEADER = re.compile(r"\.{5,}")  # table of contents: "Article 2 Court ....... 6"
DIGITS_ONLY = re.compile(r"\d+")


def normalize(page: str) -> str:
    """Rule 5: undo ligatures ("ﬁ" -> "fi") and leaked glyph names ("/f_inger")."""
    page = unicodedata.normalize("NFKC", page)
    return page.replace("/f_", "f")


def strip_lines(page: str) -> list[str]:
    """Rule 1: trim every line and drop the ones left empty."""
    return [line.strip() for line in page.split("\n") if line.strip()]


def drop_noise(lines: list[str], source: str) -> list[str]:
    """Rules 2-4: running headers, page numbers and table-of-contents lines."""
    kept: list[str] = []
    for i, line in enumerate(lines):
        previous = lines[i - 1] if i > 0 else ""

        if TOC_LEADER.search(line):
            continue
        if source == "fiba" and FIBA_HEADER.search(line):
            continue
        if source == "ifab" and IFAB_HEADER.match(line):
            continue
        # Page numbers are digit-only lines, except the Law number on a cover page.
        if DIGITS_ONLY.fullmatch(line) and previous != "Law":
            continue

        kept.append(line)
    return kept


def join_lines(lines: list[str]) -> str:
    """Rule 6: undo PDF line wrapping, but keep every block start on its own line."""
    blocks: list[str] = []
    for line in lines:
        if not blocks or BLOCK_START.match(line):
            blocks.append(line)
        elif blocks[-1].endswith("-"):
            blocks[-1] += line  # "free-" + "throw" -> "free-throw"
        else:
            blocks[-1] += " " + line
    return "\n".join(blocks)


def clean_page(page: str, source: str) -> str:
    """All rules, in order. `source` is "ifab" or "fiba"."""
    if source not in ("ifab", "fiba"):
        raise ValueError(f"unknown source: {source!r}")
    lines = strip_lines(normalize(page))
    return join_lines(drop_noise(lines, source))

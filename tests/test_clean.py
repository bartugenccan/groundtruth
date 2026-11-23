import pytest

from groundtruth.clean import clean_page, drop_noise, join_lines, normalize, strip_lines


def test_normalize_ligature_and_leaked_glyph_name():
    assert normalize("ﬁnger") == "finger"
    assert normalize("/f_inger") == "finger"


def test_strip_lines_drops_blank_lines():
    assert strip_lines("  \n15.1.3 The act  \n \nends. ") == ["15.1.3 The act", "ends."]
    assert strip_lines("   \n ") == []


def test_drop_noise_ifab_header_and_page_numbers():
    lines = [
        "91",
        "Laws of the Game 2026/27  |  Law 7  |  The Duration of the Match",
        "104 Laws of the Game 2026/27  |  Law 10  |  Determining the Outcome",
        "1. Periods of play",
    ]
    assert drop_noise(lines, "ifab") == ["1. Periods of play"]


def test_drop_noise_keeps_law_cover_number():
    assert drop_noise(["Law", "7", "The Duration of the Match"], "ifab") == [
        "Law",
        "7",
        "The Duration of the Match",
    ]


@pytest.mark.parametrize(
    "header",
    [
        "July 2026 OFFICIAL BASKETBALL RULES 2026 Page 21 of 107",
        "Page 22 of 107 OFFICIAL BASKETBALL RULES 2026 July 2026",
    ],
)
def test_drop_noise_fiba_header_in_either_order(header):
    assert drop_noise([header, "16.2 Rule"], "fiba") == ["16.2 Rule"]


def test_drop_noise_table_of_contents():
    assert drop_noise(["Article 2 Court ........ 6"], "fiba") == []


def test_join_lines_rejoins_wrapped_sentence_but_not_next_heading():
    lines = [
        "1. Periods of play",
        "A match lasts for two equal halves of 45 minutes, which may only be reduced",
        "if agreed between the referee and the two teams.",
        "2. Half-time interval",
    ]
    assert join_lines(lines) == (
        "1. Periods of play A match lasts for two equal halves of 45 minutes, "
        "which may only be reduced if agreed between the referee and the two teams.\n"
        "2. Half-time interval"
    )


def test_join_lines_keeps_bullets_and_fiba_clauses_apart():
    lines = [
        "16.2.1 A goal is credited",
        "as follows:",
        "• A free throw counts 1 point.",
        "16.2.2 Next",
    ]
    assert join_lines(lines) == (
        "16.2.1 A goal is credited as follows:\n• A free throw counts 1 point.\n16.2.2 Next"
    )


def test_join_lines_hyphen_at_line_end():
    assert join_lines(["The free-", "throw line"]) == "The free-throw line"


def test_clean_page_end_to_end_ifab():
    page = (
        "1 2a\n91\n93\n"
        "Laws of the Game 2026/27  |  Law 7  |  The Duration of the Match\n"
        "1. Periods of play\n"
        " A match lasts for two equal halves of 45 minutes, which may only be reduced  \n"
        "if agreed between the referee and the two teams before the start of the match \n"
        "and if in accordance with competition rules.\n"
        "2. Half-time interval"
    )
    assert clean_page(page, "ifab") == (
        "1 2a\n"
        "1. Periods of play A match lasts for two equal halves of 45 minutes, which may only be "
        "reduced if agreed between the referee and the two teams before the start of the match "
        "and if in accordance with competition rules.\n"
        "2. Half-time interval"
    )


def test_clean_page_rejects_unknown_source():
    with pytest.raises(ValueError):
        clean_page("x", "uefa")

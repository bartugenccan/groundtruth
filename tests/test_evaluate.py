from groundtruth.evaluate import (
    evaluate,
    format_table,
    label_ranks,
    score_questions,
    summarize,
)

CORPUS = {
    "ifab": ("Ball ball.", {"IFAB:1.1": (0, 10)}),
    "fiba": ("Team team.", {"FIBA:1.1": (0, 10)}),
}
CHUNKS = [("fiba", (0, 10)), ("ifab", (0, 10))]


def fake_embed(texts):
    return [[1.0, 0.0] if "all" in t else [0.0, 1.0] for t in texts]  # "Ball" vs "Team"


def test_other_source_keeps_its_rank_but_covers_nothing():
    retrieved = [("fiba", (0, 10)), ("ifab", (0, 5)), ("ifab", (5, 10))]
    assert label_ranks(["IFAB:1.1"], CORPUS, retrieved) == [3]


def test_evaluate_groups_by_category_and_skips_unanswerable():
    questions = [
        {"question": "ball?", "category": "single", "labels": ["IFAB:1.1"]},
        {"question": "team?", "category": "multi", "labels": ["FIBA:1.1", "IFAB:1.1"]},
        {"question": "air?", "category": "unanswerable", "labels": []},
    ]
    result = evaluate(questions, CORPUS, CHUNKS, fake_embed, fake_embed)

    assert set(result) == {"single", "multi", "all"}
    assert result["single"]["recall@1"] == 1.0
    assert result["multi"]["recall@1"] == 0.5
    assert result["multi"]["recall@5"] == 1.0
    assert result["all"]["n"] == 2
    assert "| x | all | 2 |" in format_table({"x": result})


QUESTIONS = [
    {"id": "q1", "question": "ball?", "category": "single", "labels": ["IFAB:1.1"]},
    {"id": "q2", "question": "team?", "category": "multi", "labels": ["FIBA:1.1", "IFAB:1.1"]},
    {"id": "q3", "question": "air?", "category": "unanswerable", "labels": []},
]


def test_score_questions_keeps_one_row_per_answerable_question():
    rows = score_questions(QUESTIONS, CORPUS, CHUNKS, fake_embed, fake_embed)

    assert [r["id"] for r in rows] == ["q1", "q2"]
    assert rows[1]["category"] == "multi"
    assert rows[1]["recall@1"] == 0.5


def test_summary_of_rows_is_the_old_evaluate_result():
    rows = score_questions(QUESTIONS, CORPUS, CHUNKS, fake_embed, fake_embed)

    assert summarize(rows) == evaluate(QUESTIONS, CORPUS, CHUNKS, fake_embed, fake_embed)
    assert summarize(rows)["all"]["recall@1"] == (1.0 + 0.5) / 2

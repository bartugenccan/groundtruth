"""Dense baseline: chunk both rulebooks, retrieve for every golden question, report metrics.

Run: python -m groundtruth.evaluate [golden file, default golden/v2.jsonl] [--save]

--save writes results/latest.json for the CI gate (see gate.py); default golden file only.
"""

import json
import sys
import time
from collections.abc import Callable
from pathlib import Path

from groundtruth.chunking import (
    Embedder,
    fixed_chunks,
    semantic_chunks,
    structure_chunks,
)
from groundtruth.clause_map import Span, build_clause_map
from groundtruth.corpus import PDFS, load
from groundtruth.embed import embed
from groundtruth.gate import LATEST, fingerprint
from groundtruth.matching import completion_rank
from groundtruth.metrics import ndcg_at_k, recall_at_k, reciprocal_rank
from groundtruth.search import top_k

GOLDEN = Path(__file__).resolve().parent.parent / "golden" / "v2.jsonl"
MAX_SIZE = 500
OVERLAP = 100
K = 10
CATEGORIES = ["single", "multi", "ambiguous"]  # unanswerable questions have no labels
METRICS: dict[str, Callable[[list[int | None]], float]] = {
    "recall@1": lambda ranks: recall_at_k(ranks, 1),
    "recall@5": lambda ranks: recall_at_k(ranks, 5),
    "recall@10": lambda ranks: recall_at_k(ranks, K),
    "MRR@10": lambda ranks: reciprocal_rank(ranks, K),
    "nDCG@10": lambda ranks: ndcg_at_k(ranks, K),
}

Chunk = tuple[str, Span]  # (source, span)
Corpus = dict[str, tuple[str, dict[str, Span]]]  # source -> (text, clause map)


def embed_documents(texts: list[str]) -> list[list[float]]:
    # nomic-embed-text requires a task prefix (model card); Ollama does not add it.
    return embed([f"search_document: {t}" for t in texts])


def embed_queries(texts: list[str]) -> list[list[float]]:
    return embed([f"search_query: {t}" for t in texts])


def label_ranks(
    labels: list[str], corpus: Corpus, retrieved: list[Chunk]
) -> list[int | None]:
    """Completion rank of each label in one ranked list that mixes both sources."""
    ranks = []
    for label in labels:
        source = label.split(":")[0].lower()
        text, clauses = corpus[source]
        # A chunk from the other book keeps its rank but covers nothing.
        spans = [span if s == source else (0, 0) for s, span in retrieved]
        ranks.append(completion_rank(text, clauses[label], spans))
    return ranks


def score_questions(
    questions: list[dict],
    corpus: Corpus,
    chunks: list[Chunk],
    embed_docs: Embedder,
    embed_query: Embedder,
) -> list[dict]:
    """One row per answerable question: its id, category and every metric.

    Rows stay per question so that a later comparison can pair the same
    question across two runs (bootstrap, paired differences).
    """
    answerable = [q for q in questions if q["labels"]]
    chunk_vectors = embed_docs([corpus[s][0][a:b] for s, (a, b) in chunks])
    query_vectors = embed_query([q["question"] for q in answerable])

    rows = []
    for question, query in zip(answerable, query_vectors, strict=True):
        retrieved = [chunks[i] for i in top_k(query, chunk_vectors, K)]
        ranks = label_ranks(question["labels"], corpus, retrieved)
        rows.append(
            {"id": question.get("id"), "category": question["category"]}
            | {name: metric(ranks) for name, metric in METRICS.items()}
        )
    return rows


def summarize(rows: list[dict]) -> dict[str, dict[str, float]]:
    """Mean of every metric per category and over all rows."""
    groups: dict[str, list[dict]] = {}
    for row in rows:
        for group in (row["category"], "all"):
            groups.setdefault(group, []).append(row)
    return {
        group: {"n": len(members)}
        | {m: sum(r[m] for r in members) / len(members) for m in METRICS}
        for group, members in groups.items()
    }


def evaluate(
    questions: list[dict],
    corpus: Corpus,
    chunks: list[Chunk],
    embed_docs: Embedder,
    embed_query: Embedder,
) -> dict[str, dict[str, float]]:
    """Mean of every metric per category and over all answerable questions."""
    return summarize(score_questions(questions, corpus, chunks, embed_docs, embed_query))


def format_table(results: dict[str, dict[str, dict[str, float]]]) -> str:
    lines = [
        "| chunking | category | n | " + " | ".join(METRICS) + " |",
        "|---|---|---|" + "---|" * len(METRICS),
    ]
    for strategy, groups in results.items():
        for group in [*CATEGORIES, "all"]:
            if group not in groups:
                continue
            row = groups[group]
            values = " | ".join(f"{row[m]:.3f}" for m in METRICS)
            lines.append(f"| {strategy} | {group} | {row['n']} | {values} |")
    return "\n".join(lines)


def main(golden: Path = GOLDEN, save: bool = False) -> None:
    if save and golden != GOLDEN:
        raise SystemExit("--save only works with the default golden file")
    questions = [
        json.loads(line) for line in golden.read_text().splitlines() if line.strip()
    ]
    docs = {source: load(source) for source in PDFS}
    corpus = {s: (doc.text, build_clause_map(doc)) for s, doc in docs.items()}

    chunkers: dict[str, Callable[[str, str], list[Span]]] = {
        "fixed": lambda text, source: fixed_chunks(text, MAX_SIZE, OVERLAP),
        "structure": lambda text, source: structure_chunks(text, source, MAX_SIZE),
        "semantic": lambda text, source: semantic_chunks(
            text, embed_documents, MAX_SIZE
        ),
    }

    results, per_question = {}, {}
    for name, chunker in chunkers.items():
        started = time.perf_counter()
        chunks = [
            (s, span) for s, (text, _) in corpus.items() for span in chunker(text, s)
        ]
        rows = score_questions(
            questions, corpus, chunks, embed_documents, embed_queries
        )
        results[name] = summarize(rows)
        per_question[name] = {r["id"]: round(r["recall@10"], 4) for r in rows}
        print(f"{name}: {len(chunks)} chunks, {time.perf_counter() - started:.1f} s")

    print()
    print(format_table(results))

    if save:
        latest = {
            "fingerprint": fingerprint(),
            "recall@10": {
                n: round(g["all"]["recall@10"], 4) for n, g in results.items()
            },
            # recall@10 of every question, so two runs can be paired question by question
            "per_question": {"recall@10": per_question},
        }
        LATEST.write_text(json.dumps(latest, indent=2) + "\n")
        print(f"\nsaved {LATEST}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--save"]
    main(*map(Path, args[:1]), save="--save" in sys.argv)

import pytest

from groundtruth.metrics import ndcg_at_k, recall_at_k, reciprocal_rank


@pytest.mark.parametrize(
    "ranks, k, recall, rr, ndcg",
    [
        ([3], 1, 0.0, 0.0, 0.0),
        ([3], 5, 1.0, 1 / 3, 0.5),
        ([1, 4], 5, 1.0, 1.0, 0.715),
        ([3, 2], 5, 1.0, 0.5, 0.565),  # label order does not matter
        ([1, None], 5, 0.5, 1.0, 0.5),
        ([5, None], 5, 0.5, 0.2, 0.193),
        ([1, 1], 1, 1.0, 1.0, 1.0),  # one chunk completes both
        ([1, 2], 5, 1.0, 1.0, 0.815),  # best case for separate chunks
        ([None], 5, 0.0, 0.0, 0.0),
    ],
)
def test_metrics(ranks, k, recall, rr, ndcg):
    assert recall_at_k(ranks, k) == pytest.approx(recall)
    assert reciprocal_rank(ranks, k) == pytest.approx(rr)
    assert ndcg_at_k(ranks, k) == pytest.approx(ndcg, abs=0.001)


@pytest.mark.parametrize("metric", [recall_at_k, reciprocal_rank, ndcg_at_k])
@pytest.mark.parametrize("ranks, k", [([], 5), ([1], 0), ([1], -1)])
def test_invalid_input_raises(metric, ranks, k):
    with pytest.raises(ValueError):
        metric(ranks, k)

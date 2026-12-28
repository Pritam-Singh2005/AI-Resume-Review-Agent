import numpy as np

from evaluate import evaluate, metrics, split


class FakeModel:
    """Treats only identical text as similar, so no download is needed."""
    def encode(self, texts, normalize_embeddings=True):
        vocab = sorted(set(texts))
        return np.eye(len(vocab))[[vocab.index(t) for t in texts]]


def test_metrics():
    m = metrics([True, True, False], [True, False, True])
    assert m["precision"] == 0.5 and m["recall"] == 0.5


def test_split_keeps_each_resume_on_one_side():
    tune, test = split([{"id": i} for i in "aabbcc"])
    assert not {r["id"] for r in tune} & {r["id"] for r in test}


def test_evaluate_runs_all_methods():
    rows = [{"id": i, "skill": "SQL", "truth": True, "resume": "SQL"} for i in ("a", "b")]
    results, errors, size = evaluate(rows, FakeModel())
    assert set(results) == {"exact", "semantic", "hybrid"} and size == 1 and not errors

import pytest
from src.data.mine_v2 import eligible
from src.retrieval.pipeline import METHODS, retrieve, score_head, structured
from src.retrieval.structure import features
from src.training.contrastive import sample
from src.training.rerank import group


def passage(**updates):
    return dict({"passage_id": "n", "split": "train", "document_id": "article",
                 "candidate_start_token": 24, "candidate_end_token": 60,
                 "start_token": 25, "end_token": 59, "length_tokens": 34,
                 "text": "completely different paragraph", "text_hash": "n"}, **updates)


def test_same_document_safety():
    q = {"positive_ids": ["p"], "short_answers": ["answer"], "document_id": "article"}
    pos = passage(passage_id="p", text="the answer", text_hash="p",
                  candidate_start_token=1, start_token=2, end_token=20)
    assert eligible(q, passage(), [pos])
    for overrides in ({"candidate_start_token": 1}, {"start_token": 19}, {"text": "The answer."},
                      {"split": "test"}, {"split": "validation"}, {"text_hash": "p"},
                      {"text": "answer the"}, {"passage_id": "p"}):
        assert not eligible(q, passage(**overrides), [pos])


@pytest.mark.parametrize("same", [[], ["s1"], ["s1", "s2"]])
def test_rotating_groups_and_fallback(same):
    row = dict(positive=["p1", "p2"], same=same, other=list("abcdef"))
    for epoch in range(4):
        ids = group(row, epoch)
        assert tuple(ids[:3]) == sample(row, epoch)
        assert len(set(ids)) == 4 and ids[0] == row["positive"][epoch % 2]
        if same:
            assert ids[1] in same


def test_rerank_respects_tail_and_excludes_foreign_candidates():
    source = [("a", 1), ("b", .8), ("c", .2)]
    rescored = score_head(source, {"x": 9, "a": 1, "b": 2}, 2)
    assert rescored == [("b", 2), ("a", 1), ("c", .2)]
    lookup = {pid: passage(passage_id=pid) for pid, _ in source}
    assert structured(source, lookup, 2, [1.] * 7, 0.) == source
    assert features(passage(split="test")) == features(passage())


def test_demo_and_offline_use_the_same_ranking():
    class Search:
        def search(self, query, k):
            return [("a", .9), ("b", .7), ("c", .2)][:k]

    class Rerank:
        def rerank(self, query, candidates, lookup):
            assert len(candidates) == 2
            return [("b", 5.), ("a", 2.)]

    with pytest.raises(ValueError):
        retrieve("q", {})
    result = retrieve("q", {}, dense=Search(), cross=Rerank(), rerank_depth=2)
    assert result == [("b", 5.), ("a", 2.), ("c", .2)]
    assert METHODS["E9"].compare == "E8" and METHODS["E11"].compare == "E10"
    assert METHODS["E7"].compare == "E2"


def test_early_stop_keeps_the_best_epoch(tmp_path):
    from src.training.stages import Stage
    stage = Stage.__new__(Stage)
    stage.base, stage.selected, stage.best = 4, 4, .6
    stage.updates, stage.out, stage.patience = 20, tmp_path, 3
    stage.history, stage.logs = [], []
    saved = []
    for epoch, mrr in enumerate([.59, .59, .62, .62, .6, .61], 4):
        stop = stage.record(epoch, [1., 2.], {"MRR@100": mrr}, saved.append)
        assert stop == (epoch == 9)
    assert stage.selected == 7 and saved == [tmp_path / "best"]
    stage.patience = None
    for epoch in range(10, 20):
        assert not stage.record(epoch, [1.0], {"MRR@100": .5}, saved.append)
    assert stage.selected == 7 and stage.history[-1]["epoch"] == 20


def test_cluster_bootstrap_keeps_the_document_together():
    import numpy as np
    from src.evaluation.audit_v2 import bootstrap
    # Resampling individual queries could give ±1 here. The two rows always travel together.
    deltas = np.asarray([[1., .3], [-1., .3]])
    result = bootstrap(deltas, ["doc", "doc"], replicates=20)
    np.testing.assert_allclose(result, [[0., 0.], [.3, .3]])


def test_faiss_length_sort_restores_passage_order(monkeypatch):
    import numpy as np
    from src.retrieval import dense
    class FakeEncoder:
        def __init__(self, *a, **kw):
            pass

        def encode(self, texts):
            vectors = np.zeros((len(texts), 384), dtype="float32")
            for i, text in enumerate(texts):
                vectors[i, int(text[-1])] = 1
            return vectors

    monkeypatch.setattr(dense, "Encoder", FakeEncoder)
    monkeypatch.setattr(dense, "file_hash", lambda _: "mock")
    items = [passage(passage_id=str(i), title="Test", text=str(i), length_tokens=n)
             for i, n in enumerate([3, 1, 2])]
    index = dense.Dense(items)
    assert [index.search(str(i), 1)[0][0] for i in range(3)] == ["0", "1", "2"]


def test_demo_methods_have_a_valid_comparison_and_source():
    from src.retrieval.pipeline import MODELS, CROSS
    from src.evaluation.v2 import BASELINES

    assert set(METHODS) == {*BASELINES, *(f"E{i}" for i in range(7, 16))}
    assert set(MODELS) == {"E2", "E7"}
    for code, spec in METHODS.items():
        assert spec.compare in METHODS and spec.compare != code
        assert spec.lexical != (spec.dense in MODELS)
        assert not spec.cross or spec.cross in CROSS

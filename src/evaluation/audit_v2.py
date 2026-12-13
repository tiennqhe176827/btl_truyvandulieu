"""Recompute every score, audit training boundaries, and bootstrap matched queries by article."""
import numpy as np
from src.common import dump_json, file_hash, read_jsonl
from src.data.mine_v2 import eligible
from src.data.prepare import leakage_audit
from src.evaluation.metrics import aggregate, query_metrics
from src.evaluation.v2 import check_models, rankings
from src.retrieval.pipeline import METHODS, OUTPUT, RUN, read_json
from src.training.contrastive import DATA, load_data


def bootstrap(deltas, documents, replicates=10000, seed=5411):
    _, idx = np.unique(documents, return_inverse=True)
    samples = np.random.default_rng(seed).integers(len(set(documents)),
                                                 size=(replicates, len(set(documents))))
    sums = np.zeros((len(set(documents)), deltas.shape[1]))
    np.add.at(sums, idx, deltas)
    sizes = np.bincount(idx)
    estimates = np.column_stack([sums[:, j][samples].sum(axis=1)
                                 for j in range(deltas.shape[1])]) / sizes[samples].sum(axis=1)[:, None]
    return np.percentile(estimates, [2.5, 97.5], axis=0).T


def rank(row):
    return next((i for i, p in enumerate(row["ranking"], 1) if p["passage_id"] in row["positive_ids"]), 101)


def compare(data, qs, a, b):
    keys = ["MRR@100", "Recall@10", "Hit@1", "Hit@10", "nDCG@10"]
    deltas = np.array([[x["metrics"][k] - y["metrics"][k] for k in keys]
                       for x, y in zip(data[a], data[b], strict=True)])
    docs = [q["document_id"] for q in qs]
    intervals = bootstrap(deltas, docs)
    metrics = {k: dict(delta=float(d.mean()), ci95=ci.tolist())
               for k, d, ci in zip(keys, deltas.T, intervals)}
    mrr = deltas[:, 0]
    return dict(after=a, before=b, metrics=metrics, documents=len(set(docs)),
                improved=int((mrr > 0).sum()), tied=int((mrr == 0).sum()), worse=int((mrr < 0).sum()))


def verify(split, qs, corpus, depth):
    data = {code: rankings(split, code) for code in METHODS}
    table = {r["experiment"]: r for r in read_json(OUTPUT / split / "comparison.json")}
    assert set(data) == set(table)
    for code, rows in data.items():
        for i, (q, row) in enumerate(zip(qs, rows, strict=True)):
            assert row["query_id"] == q["query_id"] and row["positive_ids"] == q["positive_ids"]
            ids = [x["passage_id"] for x in row["ranking"]]
            assert len(ids) == len(set(ids)) == 100 and all(pid in corpus for pid in ids)
            assert row["metrics"] == query_metrics(ids, q["positive_ids"])
            if int(code[1:]) >= 8:
                ref = [x["passage_id"] for x in data[METHODS[code].dense][i]["ranking"]]
                assert set(ids[:depth]) == set(ref[:depth]) and ids[depth:] == ref[depth:]
        for k, v in aggregate([r["metrics"] for r in rows]).items():
            assert abs(table[code][k] - v) < 1e-10
    return data


def main():
    if not __debug__:
        raise RuntimeError("Audit requires assertions")
    selection = read_json(OUTPUT / "selection.json")
    assert selection["hashes"] == check_models()
    corpus, train, groups, validation = load_data()
    test = read_jsonl(DATA / "queries_test.jsonl")
    leakage = leakage_audit(corpus.values(), [*train.values(), *validation, *test])
    for g in groups:
        q = train[g["query_id"]]
        positives = [corpus[i] for i in g["positive"]]
        for kind in ["same", "other"]:
            for pid in g[kind]:
                assert eligible(q, corpus[pid], positives)
                assert (corpus[pid]["document_id"] == q["document_id"]) == (kind == "same")
    for stage in ["dense", "cross"]:
        meta = read_json(RUN / stage / "selection.json")
        history = read_json(RUN / stage / "epochs.json")
        assert [r["epoch"] for r in history] == list(range(1, meta["finish"]["total_epochs"] + 1))
        assert max(history, key=lambda e: e["validation"]["MRR@100"])["epoch"] == meta["selected_epoch"]
        assert meta["updates"] == sum(not step["skipped"] for step in read_jsonl(RUN / stage / "training_loss.jsonl"))
    val = verify("validation", validation, corpus, selection["depth"])
    selected = selection["recommended"]
    assert selected == max(read_json(OUTPUT / "validation/comparison.json"), key=lambda r:r["MRR@100"])["experiment"]
    data = verify("test", test, corpus, selection["depth"])
    cases, reports = [], {}
    comparisons = [("E7","E2"), ("E11","E10"), ("E9","E8"),
                   ("E12","E7"), ("E13","E11"), ("E11","E8"), ("E12","E14"), ("E13","E15"),
                   (selected,"E2")]
    for a, b in dict.fromkeys(comparisons):
        reports[f"{a}-{b}"] = compare(data, test, a, b)
        for change in (1, -1):
            diff = [i for i in range(len(test)) if (rank(data[b][i])-rank(data[a][i]))*change > 0]
            if not diff:
                continue
            i = max(diff, key=lambda i: change*(data[a][i]["metrics"]["MRR@100"]-data[b][i]["metrics"]["MRR@100"]))
            cases.append(dict(query=test[i]["query"], query_id=test[i]["query_id"], before=b, after=a,
                              rank_before=rank(data[b][i]), rank_after=rank(data[a][i]),
                              first_before=data[b][i]["ranking"][0]["passage_id"],
                              first_after=data[a][i]["ranking"][0]["passage_id"]))
    dump_json(OUTPUT / "paired.json", dict(seed=5411, replicates=10000, comparisons=reports))
    dump_json(OUTPUT / "examples.json", cases)
    audit = dict(status="passed", leakage=leakage, train=len(train), validation=len(validation),
                 test=len(test), methods=len(data), passages=len(corpus), recommended=selected,
                 val_top1_article=sum(corpus[r["ranking"][0]["passage_id"]]["document_id"] == q["document_id"]
                                      for q, r in zip(validation, val["E2"])),
                 val_top1_positive=sum(rank(r) == 1 for r in val["E2"]),
                 hashes={s: file_hash(OUTPUT / s / "comparison.json") for s in ["validation", "test"]})
    dump_json(OUTPUT / "audit.json", audit)
    print(audit)


if __name__ == "__main__":
    main()

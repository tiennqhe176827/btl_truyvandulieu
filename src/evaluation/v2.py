"""Matched retrieval and reranking comparisons. Freeze validation choices before testing."""
import csv
import torch
from src.common import ROOT, dump_json, file_hash, read_jsonl, seed_all, write_jsonl
from src.evaluation.metrics import aggregate, query_metrics
from src.retrieval.dense import Dense, CrossReranker
from src.retrieval.pipeline import (CROSS, METHODS, MODELS, OUTPUT, RUN, read_json,
                                    score_head, structured)
from src.training.contrastive import CFG, DATA
import yaml


BASELINES = ("E1", "E2")


def rankings(split, code):
    folder = ROOT / "results" if code in BASELINES else OUTPUT
    return read_jsonl(folder / split / f"{code}_rankings.jsonl")


def metrics(rows, queries):
    return aggregate([query_metrics([pid for pid, _ in row], q["positive_ids"])
                      for row, q in zip(rows, queries, strict=True)])


def record(split, code, rows, qs, lookup, *, save_baseline=False):
    folder = ROOT / "results" if code in BASELINES else OUTPUT
    packed = []
    for row, q in zip(rows, qs, strict=True):
        ids = [pid for pid, _ in row]
        if len(set(ids)) != 100 or any(pid not in lookup for pid in ids):
            raise ValueError("Invalid ranking")
        packed.append({**{k:q[k] for k in ("query_id", "query", "positive_ids")},
                       "ranking": [dict(passage_id=pid, score=s) for pid, s in row],
                       "metrics": query_metrics(ids, q["positive_ids"])})
    if code not in BASELINES or save_baseline:
        write_jsonl(folder / split / f"{code}_rankings.jsonl", packed)
    result = dict(experiment=code, method=METHODS[code].name, n_queries=len(qs), n_passages=len(lookup),
                  **aggregate([x["metrics"] for x in packed]))
    if save_baseline:
        result.update(queries_sha256=file_hash(DATA / f"queries_{split}.jsonl"),
                      corpus_sha256=file_hash(DATA / "corpus.jsonl"))
    if code not in BASELINES or save_baseline:
        dump_json(folder / split / f"{code}_metrics.json", result)
    print(code, "MRR", round(result["MRR@100"], 5), "Recall@10", round(result["Recall@10"], 5), flush=True)
    return result


def check_models():
    hashes = {}
    for name in ("dense", "cross"):
        run = RUN / name
        meta = read_json(run / "selection.json")
        hashes[name] = file_hash(run / "best/model.safetensors")
        if (hashes[name] != meta["weights"] or meta["updates"] < 1
                or meta["mining"] != file_hash(OUTPUT / "mining.json")
                or meta["validation"] != file_hash(DATA / "queries_validation.jsonl")
                or meta["config"] != yaml.safe_load(CFG.read_text(encoding="utf-8"))):
            raise ValueError(f"Stale checkpoint {name}")
    hashes["structure"] = file_hash(RUN / "structure.json")
    hashes["base_cross"] = file_hash(ROOT / "checkpoints/ms-marco-MiniLM-L6-v2/model.safetensors")
    if read_json(RUN / "structure.json")["mining"] != file_hash(OUTPUT / "mining.json"):
        raise ValueError("Stale structure weights")
    return hashes


def baseline(split, qs, code):
    meta = read_json(ROOT / "results" / split / f"{code}_metrics.json")
    rows = rankings(split, code)
    if (meta["queries_sha256"] != file_hash(DATA / f"queries_{split}.jsonl")
            or meta["corpus_sha256"] != file_hash(DATA / "corpus.jsonl")
            or [r["query_id"] for r in rows] != [q["query_id"] for q in qs]):
        raise ValueError(f"Stale baseline {code}")
    return [[(x["passage_id"], x["score"]) for x in r["ranking"]] for r in rows]


def evaluate(split, lookup, dense, cross, selection):
    qs = read_jsonl(DATA / f"queries_{split}.jsonl")
    depth = selection["depth"]
    runs = {code: baseline(split, qs, code) for code in BASELINES}
    runs["E7"] = [dense.search(q["query"]) for q in qs]
    # Score the union once per query. Each branch only gets its own top-k back.
    for ce, a, b in [("base", "E8", "E10"), ("tuned", "E9", "E11")]:
        runs[a], runs[b] = [], []
        for i, q in enumerate(qs):
            first, second = runs["E2"][i], runs["E7"][i]
            union = list(dict(first[:depth] + second[:depth]).items())
            scores = dict(cross[ce].rerank(q["query"], union, lookup, batch_size=32))
            runs[a].append(score_head(first, scores, depth))
            runs[b].append(score_head(second, scores, depth))
            if (i + 1) % 50 == 0:
                print(split, ce, i + 1, flush=True)
    weights = read_json(RUN / "structure.json")["weights"]
    dense_grid = [0., .01, .025, .05, .1]
    cross_grid = [0., .5, 1., 2., 4.]
    for code, source, grid in [("E12", "E7", dense_grid), ("E13", "E11", cross_grid),
                               ("E14", "E2", dense_grid), ("E15", "E8", cross_grid)]:
        def adjust(scale):
            return [structured(r, lookup, depth, weights, scale) for r in runs[source]]
        if split == "validation":
            scores = [{"scale": x, "mrr": metrics(adjust(x), qs)["MRR@100"]} for x in grid]
            selection[code] = {"scale": max(scores, key=lambda r: r["mrr"])["scale"], "grid": scores}
        runs[code] = adjust(selection[code]["scale"])
    table = [record(split, code, runs[code], qs, lookup) for code in METHODS]
    with (OUTPUT / split / "comparison.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=table[0])
        writer.writeheader()
        writer.writerows(table)
    dump_json(OUTPUT / split / "comparison.json", table)
    return table


def main():
    seed_all()
    print(torch.cuda.get_device_name(), flush=True)
    cfg = yaml.safe_load(CFG.read_text(encoding="utf-8"))
    selection = dict(depth=cfg["rerank_depth"], hashes=check_models(), criterion="validation MRR@100",
                     corpus=file_hash(DATA / "corpus.jsonl"))
    corpus = read_jsonl(DATA / "corpus.jsonl")
    lookup = {p["passage_id"]: p for p in corpus}
    dense = Dense(corpus, MODELS["E7"], ROOT / "results/indices/E7")
    cross = {k: CrossReranker(model) for k, model in CROSS.items()}
    table = evaluate("validation", lookup, dense, cross, selection)
    selection["recommended"] = max(table, key=lambda r: r["MRR@100"])["experiment"]
    dump_json(OUTPUT / "selection.json", selection)
    print("Locked", selection, flush=True)
    evaluate("test", lookup, dense, cross, read_json(OUTPUT / "selection.json"))


if __name__ == "__main__":
    main()

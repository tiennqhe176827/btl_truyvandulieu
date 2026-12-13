"""Listwise adaptation of the pretrained MS MARCO reranker on training groups."""
import json
import math
import random
import numpy as np
import torch
import torch.nn.functional as F
import yaml

from src.common import ROOT, file_hash, read_jsonl, seed_all
from src.evaluation.metrics import aggregate, query_metrics
from src.retrieval.dense import CrossReranker
from src.training.stages import Stage
from src.training.contrastive import (CFG, DATA, load_data, optimize,
                                      passage_text, sample, schedule)


def candidates(split, queries):
    base = ROOT / "results" / split
    meta = json.loads((base / "E2_metrics.json").read_text(encoding="utf-8"))
    if (meta["queries_sha256"] != file_hash(DATA / f"queries_{split}.jsonl")
            or meta["corpus_sha256"] != file_hash(DATA / "corpus.jsonl")):
        raise ValueError("E2 rankings are stale")
    rows = read_jsonl(base / "E2_rankings.jsonl")
    if [r["query_id"] for r in rows] != [q["query_id"] for q in queries]:
        raise ValueError("E2 query order changed")
    return [[p["passage_id"] for p in r["ranking"]] for r in rows]


def group(row, epoch):
    pos, local, other = sample(row, epoch)
    choices = row["same"] + row["other"]
    extra = next(pid for pid in choices if pid not in {local, other})
    return [pos, local, other, extra]


def inputs(ce, qs, ids, corpus):
    return ce.tokenizer(qs, [passage_text(corpus[x]) for x in ids], padding=True,
                        truncation=True, max_length=ce.max_length, return_tensors="pt")


@torch.inference_mode()
def validate(ce, batches, rankings, validation, depth):
    ce.model.eval()
    with torch.autocast("cuda"):
        logits = torch.cat([ce.model(**{k: v.cuda() for k, v in x.items()}).logits
                            for x in batches]).float().reshape(-1, depth)
    order = logits.argsort(dim=1, descending=True).tolist()
    return aggregate([query_metrics([row[i] for i in idx] + row[depth:], q["positive_ids"])
                      for idx, row, q in zip(order, rankings, validation)])


def main(extend=False):
    cfg = yaml.safe_load(CFG.read_text(encoding="utf-8"))
    seed_all(cfg["seed"])
    stage = Stage("cross", cfg, extend)
    corpus, train, pools, validation = load_data()
    ce = CrossReranker(stage.source) if extend else CrossReranker()
    size, depth = 6, cfg["rerank_depth"]
    steps = math.ceil(len(pools) / size) * stage.epochs
    optimizer = schedule(ce.model, stage.lr, steps, cfg)
    rankings = candidates("validation", validation)
    pairs = [(q["query"], pid) for q, row in zip(validation, rankings) for pid in row[:depth]]
    batches = [inputs(ce, *map(list, zip(*pairs[i:i + 32])), corpus) for i in range(0, len(pairs), 32)]
    def save(path):
        ce.model.save_pretrained(path, safe_serialization=True)
        ce.tokenizer.save_pretrained(path)
    for epoch in range(stage.base, stage.base + stage.epochs):
        ce.model.train()
        random.Random(cfg["seed"] + epoch).shuffle(pools)
        losses = []
        for i in range(0, len(pools), size):
            batch = pools[i:i + size]
            ids = [pid for r in batch for pid in group(r, epoch)]
            qs = [train[r["query_id"]]["query"] for r in batch for _ in range(4)]
            tokens = inputs(ce, qs, ids, corpus).to("cuda")
            with torch.autocast("cuda"):
                logits = ce.model(**tokens).logits.reshape(len(batch), 4)
            loss = F.cross_entropy(logits.float() / 2, torch.zeros(len(batch), dtype=torch.long, device="cuda"))
            ok = optimize(loss, ce.model, *optimizer)
            stage.step(epoch, loss.item(), ok)
            losses.append(loss.item())
            if i % (size * 40) == 0:
                print(epoch + 1, stage.updates, np.mean(losses), flush=True)
        val = validate(ce, batches, rankings, validation, depth)
        if stage.record(epoch, losses, val, save):
            break
    stage.finish(candidates="E2", batch_size=size)


if __name__ == "__main__":
    main()

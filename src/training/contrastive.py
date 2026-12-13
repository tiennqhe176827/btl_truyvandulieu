"""GPU retraining with same-document negatives, masked in-batch loss and full validation."""
import json
import math
import random

import numpy as np
import torch
import torch.nn.functional as F
import yaml
from transformers import get_linear_schedule_with_warmup

from src.common import ROOT, file_hash, read_jsonl, seed_all
from src.data.mine_v2 import DATA, OUT, WEIGHTS
from src.evaluation.metrics import aggregate, query_metrics
from src.retrieval.dense import Encoder
from src.training.stages import RUN, Stage

CFG = ROOT / "configs/v2.yaml"


def passage_text(p):
    return p["title"] + " [SEP] " + p["text"]


def load_data():
    audit = json.loads((OUT / "mining.json").read_text(encoding="utf-8"))
    for key, path in [("pools", OUT / "pools.jsonl"), ("train", DATA / "queries_train.jsonl"),
                      ("corpus", DATA / "corpus.jsonl"), ("weights", WEIGHTS)]:
        if file_hash(path) != audit[key]:
            raise ValueError(f"{key} changed since mining")
    corpus = {p["passage_id"]: p for p in read_jsonl(DATA / "corpus.jsonl")}
    train = {q["query_id"]: q for q in read_jsonl(DATA / "queries_train.jsonl")}
    pools = read_jsonl(OUT / "pools.jsonl")
    if [r["query_id"] for r in pools] != list(train):
        raise ValueError("Missing training queries")
    for r in pools:
        q = train[r["query_id"]]
        negatives = r["same"] + r["other"]
        if (q["split"] != "train" or set(q["positive_ids"]) != set(r["positive"])
                or set(negatives).intersection(r["positive"])
                or any(corpus[pid]["split"] != "train" for pid in r["positive"] + negatives)):
            raise ValueError("Invalid training group")
    return corpus, train, pools, read_jsonl(DATA / "queries_validation.jsonl")


def sample(row, epoch):
    # Prioritize answer-containing positives. Rotate hard examples without changing labels.
    same, other = row["same"], row["other"]
    return (row["positive"][epoch % min(2, len(row["positive"]))],
            same[epoch % len(same)] if same else other[(epoch + 1) % len(other)],
            other[epoch % len(other)])


def schedule(model, lr, steps, cfg):
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=cfg["weight_decay"], fused=True)
    scheduler = get_linear_schedule_with_warmup(opt, int(steps * cfg["warmup"]), steps)
    return opt, scheduler, torch.amp.GradScaler("cuda", init_scale=4096)


def optimize(loss, model, opt, scheduler, scaler):
    if not torch.isfinite(loss):
        raise ValueError("Non-finite loss")
    scaler.scale(loss).backward()
    scaler.unscale_(opt)
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
    scale = scaler.get_scale()
    scaler.step(opt)
    scaler.update()
    opt.zero_grad(set_to_none=True)
    if scaler.get_scale() < scale:
        return False
    scheduler.step()
    return True


def contrastive_loss(model, batch, train, corpus, epoch, temp):
    qs = [train[r["query_id"]] for r in batch]
    ids = [pid for r in batch for pid in sample(r, epoch)]
    # Only explicitly filtered own negatives may compete within the target article.
    valid = [[j // 3 == i or (corpus[pid]["document_id"] != q["document_id"]
              and corpus[pid]["text_hash"] not in hashes)
              for j, pid in enumerate(ids)]
             for i, q in enumerate(qs)
             for hashes in [{corpus[x]["text_hash"] for x in q["positive_ids"]}]]
    with torch.autocast("cuda"):
        q = model([x["query"] for x in qs])
        docs = model([passage_text(corpus[x]) for x in ids])
    logits = (q.float() @ docs.float().T) / temp
    logits.masked_fill_(~torch.tensor(valid, device="cuda"), -torch.inf)
    return F.cross_entropy(logits, torch.arange(len(batch), device="cuda") * 3)


def prepare_batches(model, corpus, size=128):
    # Length buckets reduce padding. Keep token IDs on CPU between epochs.
    ids = sorted(corpus, key=lambda x: corpus[x]["length_tokens"])
    batches = []
    for i in range(0, len(ids), size):
        texts = [passage_text(corpus[x]) for x in ids[i:i + size]]
        tokens = model.tokenizer(texts, padding=True, truncation=True, max_length=model.max_length,
                                 return_tensors="pt")
        batches.append({k: v.int() for k, v in tokens.items()})
    return ids, batches


@torch.inference_mode()
def validate(model, ids, batches, validation):
    model.eval()
    vectors = []
    with torch.autocast("cuda", cache_enabled=True):
        for i, tokens in enumerate(batches):
            vectors.append(model.embed_tokens({k: v.cuda() for k, v in tokens.items()}).float())
            if (i + 1) % 250 == 0:
                print("Validation batches", i + 1, "/", len(batches), flush=True)
        queries = model([q["query"] for q in validation]).float()
    ranks = (queries @ torch.cat(vectors).T).topk(100).indices.tolist()
    return aggregate([query_metrics([ids[i] for i in rank], q["positive_ids"])
                      for q, rank in zip(validation, ranks)])


def main(extend=False):
    cfg = yaml.safe_load(CFG.read_text(encoding="utf-8"))
    seed_all(cfg["seed"])
    stage = Stage("dense", cfg, extend)
    corpus, train, pools, validation = load_data()
    model = Encoder(stage.source, attention="sdpa") if extend else Encoder(attention="sdpa")
    size = cfg["batch_size"]
    steps = math.ceil(len(pools) / size) * stage.epochs
    optimizer = schedule(model, stage.lr, steps, cfg)
    ids, batches = None, None
    for epoch in range(stage.base, stage.base + stage.epochs):
        model.train()
        random.Random(cfg["seed"] + epoch).shuffle(pools)
        losses = []
        for i in range(0, len(pools), size):
            batch = pools[i:i + size]
            loss = contrastive_loss(model, batch, train, corpus, epoch, cfg["temperature"])
            ok = optimize(loss, model, *optimizer)
            stage.step(epoch, loss.item(), ok)
            losses.append(loss.item())
            if i % (size * 20) == 0:
                print(epoch + 1, stage.updates, np.mean(losses), flush=True)
        print("Validating", epoch + 1, flush=True)
        if batches is None:
            ids, batches = prepare_batches(model, corpus)
        val = validate(model, ids, batches, validation)
        if stage.record(epoch, losses, val, model.save):
            break
    stage.finish()


if __name__ == "__main__":
    main()

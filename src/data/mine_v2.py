"""Mine two pools against frozen E2, with no held-out candidates or labels."""
import json
from collections import defaultdict
import numpy as np
import torch
from src.common import ROOT, dump_json, file_hash, normal, read_jsonl, seed_all, write_jsonl
from src.data.negatives import safe_negative
from src.retrieval.dense import Dense

DATA = ROOT / "data/processed"
OUT = ROOT / "results/v2"
WEIGHTS = ROOT / "checkpoints/all-MiniLM-L6-v2/model.safetensors"


def eligible(q, passage, positives):
    if passage["document_id"] == q["document_id"]:
        for p in positives:
            if (passage["candidate_start_token"] == p["candidate_start_token"]
                    or max(passage["start_token"], p["start_token"]) <
                    min(passage["end_token"], p["end_token"])):
                return False
    return safe_negative(q, passage, positives, allow_same_document=True)


def contains_answer(q, p):
    text = " " + normal(p["text"]) + " "
    return any(" " + a + " " in text for a in q["short_answers"])


def main():
    seed_all()
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA required for mining")
    corpus = read_jsonl(DATA / "corpus.jsonl")
    qs = read_jsonl(DATA / "queries_train.jsonl")
    cache = ROOT / "results/indices/E2"
    # IndexFlatIP stores the complete float32 vectors in corpus order.
    index = Dense(corpus, cache_dir=cache)
    meta = json.loads((cache / "manifest.json").read_text(encoding="utf-8"))
    if (meta["ids"] != [p["passage_id"] for p in corpus] or meta["max_length"] != 192
            or meta["corpus_sha256"] != file_hash(DATA / "corpus.jsonl")
            or meta["weights_sha256"] != file_hash(WEIGHTS)):
        raise ValueError("Rebuild E2 index before mining")
    ix = [i for i, p in enumerate(corpus) if p["split"] == "train"]
    passages = [corpus[i] for i in ix]
    by_doc = defaultdict(list)
    by_id = {}
    for i, p in enumerate(passages):
        by_doc[p["document_id"]].append(i)
        by_id[p["passage_id"]] = i
    vectors = torch.from_numpy(index.index.reconstruct_n(0, len(corpus))[ix]).cuda()
    queries = torch.from_numpy(index.encoder.encode([q["query"] for q in qs])).cuda()
    del index
    scores = queries @ vectors.T
    scores = scores.cpu().numpy()
    rows = []
    for n, q in enumerate(qs):
        if q["split"] != "train":
            raise ValueError("Unexpected split")
        positives = [passages[by_id[pid]] for pid in q["positive_ids"]]
        positives.sort(key=lambda p: (contains_answer(q, p), scores[n, by_id[p["passage_id"]]]), reverse=True)
        same = sorted(by_doc[q["document_id"]], key=lambda i: -scores[n, i])
        outside = scores[n].copy()
        outside[same] = -np.inf
        top = np.argpartition(-outside, 199)[:200]
        other = sorted(top, key=lambda i: -outside[i])
        def pool(indices):
            found, seen = [], set()
            for i in indices:
                p = passages[i]
                if p["text_hash"] not in seen and eligible(q, p, positives):
                    found.append(p["passage_id"])
                    seen.add(p["text_hash"])
                if len(found) == 6:
                    break
            return found
        row = {"query_id": q["query_id"], "positive": [p["passage_id"] for p in positives],
               "same": pool(same), "other": pool(other)}
        if not row["other"]:
            raise ValueError(q["query_id"])
        rows.append(row)
    write_jsonl(OUT / "pools.jsonl", rows)
    audit = {"questions": len(rows), "train_passages": len(ix),
             "with_same": sum(bool(r["same"]) for r in rows),
             "same_pairs": sum(len(r["same"]) for r in rows),
             "other_pairs": sum(len(r["other"]) for r in rows),
             "corpus": meta["corpus_sha256"], "weights": meta["weights_sha256"],
             "train": file_hash(DATA / "queries_train.jsonl"), "pools": file_hash(OUT / "pools.jsonl")}
    dump_json(OUT / "mining.json", audit)
    print(audit)


if __name__ == "__main__":
    main()

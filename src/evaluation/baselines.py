"""Rebuild the two reference rankings when preparing a new corpus."""
from src.common import ROOT, read_jsonl, seed_all
from src.evaluation.v2 import DATA, record
from src.retrieval.bm25 import BM25
from src.retrieval.dense import Dense


def main():
    seed_all()
    corpus = read_jsonl(DATA / "corpus.jsonl")
    lookup = {p["passage_id"]: p for p in corpus}
    for code in ("E1", "E2"):
        index = BM25(corpus) if code == "E1" else Dense(corpus, cache_dir=ROOT / "results/indices/E2")
        for split in ("validation", "test"):
            queries = read_jsonl(DATA / f"queries_{split}.jsonl")
            rows = [index.search(q["query"], 100) for q in queries]
            record(split, code, rows, queries, lookup, save_baseline=True)
        del index


if __name__ == "__main__":
    main()

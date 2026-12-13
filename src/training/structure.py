"""Fit a regularized pairwise linear ranker to same-document training pairs."""
import torch
import torch.nn.functional as F
from src.common import dump_json, file_hash, seed_all
from src.retrieval.structure import features
from src.training.contrastive import OUT, RUN, load_data


def main():
    seed_all()
    corpus, _, pools, _ = load_data()
    pairs = [(r["positive"][0], n) for r in pools for n in r["same"]]
    def matrix(ids):
        return torch.tensor([features(corpus[pid]) for pid in ids], device="cuda")
    differences = matrix(p for p, _ in pairs) - matrix(n for _, n in pairs)
    weights = torch.zeros(differences.shape[1], requires_grad=True, device="cuda")
    optimizer = torch.optim.Adam([weights], lr=0.05)
    for _ in range(400):
        loss = F.softplus(-(differences @ weights)).mean() + 0.005 * weights.square().sum()
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    fit = dict(gpu=torch.cuda.get_device_name(), pairs=len(pairs), weights=weights.tolist(),
               objective=loss.item(), mining=file_hash(OUT / "mining.json"))
    dump_json(RUN / "structure.json", fit)
    print(fit)


if __name__ == "__main__":
    main()

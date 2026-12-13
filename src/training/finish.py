"""Complete all requested training epochs without early stopping."""
import argparse
import gc
import torch
from src.training import contrastive, rerank


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", choices=["dense", "cross", "both"], default="both")
    args = p.parse_args()
    for name, trainer in (("cross", rerank), ("dense", contrastive)):
        if args.model in ("both", name):
            torch.cuda.reset_peak_memory_stats()
            trainer.main(extend="finish")
            gc.collect()
            torch.cuda.empty_cache()


if __name__ == "__main__":
    main()

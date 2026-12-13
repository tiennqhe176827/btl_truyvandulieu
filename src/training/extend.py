"""Train from the two best initial checkpoints, preserving an immutable copy of each."""
import gc
import torch
from src.training import contrastive, rerank


def main():
    for trainer in (rerank, contrastive):
        torch.cuda.reset_peak_memory_stats()
        trainer.main(extend=True)
        gc.collect()
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()

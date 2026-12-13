"""Validate both extended training runs before updating the active models together."""
import shutil
import yaml
from src.common import file_hash
from src.training.stages import RUN, EXTEND, FINISH, read


def main():
    for name in ("dense", "cross"):
        initial = RUN / "initial" / name
        folder = RUN / "final" / name
        before = read(initial / "selection.json")
        after = read(folder / "selection.json")
        history = read(folder / "epochs.json")
        best = max(history, key=lambda row: row["validation"]["MRR@100"])
        if (after["extension"] != yaml.safe_load(EXTEND.read_text(encoding="utf-8"))
                or after["finish"] != yaml.safe_load(FINISH.read_text(encoding="utf-8"))
                or [r["epoch"] for r in history] != list(range(1, after["finish"]["total_epochs"] + 1))
                or after["updates"] <= before["updates"]
                or after["weights"] != file_hash(folder / "best/model.safetensors")
                or after["validation_mrr"] < before["validation_mrr"]
                or best["epoch"] != after["selected_epoch"]
                or best["validation"]["MRR@100"] != after["validation_mrr"]
                or any(before[k] != after[k] for k in ("config", "mining", "validation"))):
            raise ValueError(f"Incomplete or inconsistent second stage for {name}")
        print(name, "best epoch", best["epoch"], "MRR", after["validation_mrr"])
    for name in ("dense", "cross"):
        shutil.copytree(RUN / "final" / name, RUN / name, dirs_exist_ok=True)


if __name__ == "__main__":
    main()

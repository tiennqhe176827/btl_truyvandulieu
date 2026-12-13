"""Keep one validation history across lower-LR restarts from the best checkpoint."""
import json
import shutil
import time
import torch
import yaml

from src.common import ROOT, dump_json, file_hash, read_jsonl, write_jsonl
from src.data.mine_v2 import DATA, OUT

RUN = ROOT / "checkpoints/v2"
EXTEND = ROOT / "configs/extend.yaml"
FINISH = ROOT / "configs/finish.yaml"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Stage:
    def __init__(self, name, cfg, extend):
        self.name = name
        self.out = RUN / name
        self.cfg = cfg
        self.start = time.monotonic()
        self.device = torch.cuda.get_device_name()
        self.logs, self.history = [], []
        self.best = -1
        self.selected = self.updates = self.base = 0
        self.source = None
        self.extra = None
        self.final = None
        self.restart = None
        self.lr = cfg["learning_rate" if name == "dense" else "cross_lr"]
        self.epochs = cfg["epochs" if name == "dense" else "cross_epochs"]
        self.patience = cfg["patience"]
        self.seconds = self.peak = 0
        if extend:
            self.extra = read_extra = yaml.safe_load(EXTEND.read_text(encoding="utf-8"))
            finishing = extend == "finish"
            if finishing:
                self.out = RUN / "continuation" / name
            previous = read(self.out / "selection.json")
            if (previous["config"] != cfg or previous.get("extension") != (self.extra if finishing else None) or
                    previous["weights"] != file_hash(self.out / "best/model.safetensors") or
                    previous["mining"] != file_hash(OUT / "mining.json") or
                    previous["validation"] != file_hash(DATA / "queries_validation.jsonl")):
                raise ValueError("Run the matching first stage before extending")
            if finishing:
                base_dir = self.out
                self.out = RUN / "final" / name
            else:
                base_dir = RUN / "initial" / name
                shutil.copytree(self.out, base_dir, dirs_exist_ok=True)
                self.out = RUN / "continuation" / name
            shutil.copytree(base_dir, self.out, dirs_exist_ok=True)
            self.source = str(base_dir / "best")
            self.history = read(base_dir / "epochs.json")
            self.logs = read_jsonl(base_dir / "training_loss.jsonl")
            self.base = len(self.history)
            self.best = previous["validation_mrr"]
            self.selected = previous["selected_epoch"]
            self.updates = previous["updates"]
            self.seconds = previous["seconds"]
            self.peak = previous["peak_mib"]
            self.lr = read_extra[name + "_lr"]
            self.epochs = read_extra["additional_epochs"]
            self.patience = read_extra["patience"]
            if finishing:
                self.final = yaml.safe_load(FINISH.read_text(encoding="utf-8"))
                self.lr = self.final[name + "_lr"]
                self.epochs = self.final["total_epochs"] - self.base
                self.patience = None
                if self.epochs <= 0 or self.history[-1]["updates"] != previous["updates"]:
                    raise ValueError("Expected a completed intermediate stage below the requested epoch count")
                self.restart = dict(after_epoch=self.base, from_epoch=self.selected,
                                    source_sha256=previous["weights"])
        print(name, self.device, "start", self.base, "lr", self.lr, "target", self.best, flush=True)

    def step(self, epoch, loss, ok):
        self.updates += int(ok)
        self.logs.append(dict(epoch=epoch + 1, updates=self.updates, loss=loss, skipped=not ok))

    def record(self, epoch, losses, val, save):
        self.history.append(dict(epoch=epoch + 1, updates=self.updates, loss=sum(losses) / len(losses),
                                 validation=val))
        print(self.history[-1], flush=True)
        if val["MRR@100"] > self.best:
            self.selected, self.best = epoch + 1, val["MRR@100"]
            save(self.out / "best")
        dump_json(self.out / "epochs.json", self.history)
        write_jsonl(self.out / "training_loss.jsonl", self.logs)
        return self.patience is not None and epoch + 1 - max(self.selected, self.base) >= self.patience

    def finish(self, **details):
        dump_json(self.out / "selection.json", dict(
            config=self.cfg, gpu=self.device, peak_mib=max(self.peak, torch.cuda.max_memory_allocated()/2**20),
            seconds=self.seconds + time.monotonic() - self.start, updates=self.updates,
            selected_epoch=self.selected, validation_mrr=self.best, validation_precision="fp16 autocast",
            weights=file_hash(self.out / "best/model.safetensors"), mining=file_hash(OUT / "mining.json"),
            validation=file_hash(DATA / "queries_validation.jsonl"), extension=self.extra,
            finish=self.final, restart=self.restart, **details))

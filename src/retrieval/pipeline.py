"""Shared method definitions and scoring for offline evaluation and Gradio."""
from dataclasses import dataclass
import json
from src.common import ROOT
from src.retrieval.structure import adjustment

RUN = ROOT / "checkpoints/v2"
OUTPUT = ROOT / "results/v2"
MODELS = {"E2": "sentence-transformers/all-MiniLM-L6-v2",
          "E7": str(RUN / "dense/best")}
CROSS = {"base": "cross-encoder/ms-marco-MiniLM-L6-v2", "tuned": str(RUN / "cross/best")}


@dataclass(frozen=True)
class Method:
    name: str
    dense: str = ""
    lexical: bool = False
    cross: str = ""
    compare: str = "E2"
    structure: bool = False

    @property
    def unit(self):
        if self.structure:
            return "điểm kết hợp"
        if self.cross:
            return "Cross-Encoder logit"
        if self.lexical:
            return "BM25"
        return "cosine"


METHODS = {
    "E1": Method("BM25", lexical=True),
    "E2": Method("Pretrained MiniLM", "E2", compare="E7"),
    "E7": Method("MiniLM đa ứng viên", "E7"),
    "E8": Method("E2 + Cross-Encoder gốc", "E2", cross="base"),
    "E9": Method("E2 + Cross-Encoder fine-tuned", "E2", cross="tuned", compare="E8"),
    "E10": Method("E7 + Cross-Encoder gốc", "E7", cross="base", compare="E7"),
    "E11": Method("E7 + Cross-Encoder fine-tuned", "E7", cross="tuned", compare="E10"),
    "E12": Method("E7 + vị trí và độ dài", "E7", compare="E7", structure=True),
    "E13": Method("E11 + vị trí và độ dài", "E7", cross="tuned", compare="E11", structure=True),
    "E14": Method("E2 + vị trí và độ dài", "E2", structure=True),
    "E15": Method("E8 + vị trí và độ dài", "E2", cross="base", compare="E8", structure=True),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def label(code):
    return code + " " + METHODS[code].name


def score_head(ranking, scores, depth):
    head = sorted([(pid, scores[pid]) for pid, _ in ranking[:depth]], key=lambda x: (-x[1], x[0]))
    return head + ranking[depth:]


def structured(ranking, lookup, depth, weights, scale):
    scores = {pid: score + scale * adjustment(lookup[pid], weights) for pid, score in ranking[:depth]}
    return score_head(ranking, scores, depth)


def retrieve(query, lookup, lexical=None, dense=None, cross=None, depth=100, rerank_depth=40):
    if (lexical is None) == (dense is None):
        raise ValueError("Choose exactly one candidate generator")
    source = lexical if lexical is not None else dense
    result = source.search(query, depth)
    if cross:
        scores = dict(cross.rerank(query, result[:rerank_depth], lookup))
        result = score_head(result, scores, rerank_depth)
    return result

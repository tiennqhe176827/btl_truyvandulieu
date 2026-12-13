"""Observable passage features only. No source split, document identity or qrels."""
import math


def features(p):
    start = p["candidate_start_token"]
    length = p["length_tokens"]
    return [math.log1p(start), float(start < 100), float(start < 500),
            math.log1p(p["start_token"] - start), length / 100,
            float(length == 160), math.log1p(p["candidate_end_token"] - start)]


def adjustment(p, weights):
    return sum(x * w for x, w in zip(features(p), weights, strict=True))

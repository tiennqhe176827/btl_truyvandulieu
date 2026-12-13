"""Smoke-test the actual Gradio callback against recorded top-3 results."""
import os
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
import json
from src.common import dump_json, seed_all
from src.demo.app import build_app, search
from src.evaluation.v2 import rankings
from src.retrieval.pipeline import METHODS, OUTPUT, label


def main():
    seed_all()
    app = build_app()
    checks = {}
    for code in METHODS:
        row = rankings("test", code)[0]
        left, right, timing = search(row["query"], label(code), 3, True)
        assert label(code) in left and label(METHODS[code].compare) in right
        assert left.count("<article") == right.count("<article") == 3
        expected = [x["passage_id"] for x in row["ranking"][:3]]
        positions = [left.index(pid) for pid in expected]
        assert positions == sorted(positions)
        checks[code] = {"query": row["query"], "top3": expected, "timing": json.loads(timing)}
        print("verified", code, flush=True)
    dump_json(OUTPUT / "demo.json", dict(status="passed", methods=checks, scope="Gradio callbacks, no browser"))
    app.close()


if __name__ == "__main__":
    main()

"""Validate the served TWM (Member D, Part 1, step 4): Word2World's single-step accuracy on their TextWorld
test split, computed exactly as their scripts/single_step_accuracy/run.py does. For every conversation
prefix ending in a user action, predict the next assistant turn and score exact match after .strip().
Compare the average with the paper's number before trusting any simulated score.

  uv run python scripts/twm_single_step_accuracy.py                         # downloads the data on first use
  uv run python scripts/twm_single_step_accuracy.py --limit 20 --concurrency 8
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.common import ROOT  # noqa: E402

DATA_URL = ("https://huggingface.co/datasets/X1AOX1A/LLMasWorldModels/resolve/main/"
            "llama_factory/textworld_test_173.json")
DATA_PATH = ROOT / "data" / "word2world" / "textworld_test_173.json"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=DATA_PATH)
    ap.add_argument("--limit", type=int, default=None, help="first N conversations only")
    ap.add_argument("--concurrency", type=int, default=16)
    ap.add_argument("--twm-model", default=None)
    ap.add_argument("--twm-base-url", default=None)
    ap.add_argument("--out", type=Path, default=ROOT / "runs" / "twm_validation" / "single_step_metrics.json")
    args = ap.parse_args()

    if not args.data.exists():
        args.data.parent.mkdir(parents=True, exist_ok=True)
        print(f"downloading {DATA_URL}")
        urllib.request.urlretrieve(DATA_URL, args.data)
    data = json.loads(args.data.read_text())[: args.limit]

    # identical prefix construction to Word2World's run.py
    convs, truths, steps = [], [], []
    for item in data:
        n = len(item["messages"])
        if n % 2 != 0:
            n -= 1
        for i in range(0, n, 2):
            convs.append(item["messages"][: i + 2])
            truths.append(item["messages"][i + 2]["content"])
            steps.append(i // 2 + 1)

    from llm.client import build_llm

    llm = build_llm("TWM", args.twm_model, args.twm_base_url, temperature=0, max_tokens=2000)
    with ThreadPoolExecutor(args.concurrency) as pool:
        preds = list(pool.map(lambda c: llm.chat(c, temperature=0, max_tokens=2000).text, convs))

    correct = [p.strip() == t.strip() for p, t in zip(preds, truths)]
    by_step: dict[int, list[bool]] = {}
    for s, c in zip(steps, correct):
        by_step.setdefault(s, []).append(c)
    metrics = {
        "model": llm.model, "n_predictions": len(correct), "average_accuracy": sum(correct) / len(correct),
        "accuracy_by_step": {s: sum(v) / len(v) for s, v in sorted(by_step.items())},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps({k: metrics[k] for k in ("model", "n_predictions", "average_accuracy")}, indent=2))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

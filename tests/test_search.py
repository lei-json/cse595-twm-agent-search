"""Member C's search loop: meta-agent parsing/validation/retries, random arm, archive + hidden scoring."""

import json
import random

import pytest

from agent.designs import load_designs
from env.common import CONFIGS_DIR
from llm.fake import FakeLLM
from search.loop import Search
from search.meta import MetaProposer, check_designs, parse_designs, visible_archive
from search.space import RandomProposer, design_key

POOL = {d["id"]: d for d in load_designs(CONFIGS_DIR / "designs" / "angle1")}
INITIAL = [POOL[i] for i in ("d01", "d03", "d06", "d09")]


def new_design(i, **kw):
    return {"planning": bool(i & 1), "react": True, "reflection": bool(i & 2), "memory": bool(i & 4),
            "validity_check": True, "strategy": f"strategy number {i}", **kw}


def test_parse_designs_variants():
    assert parse_designs('```json\n{"designs": [{"a": 1}]}\n```') == [{"a": 1}]
    assert parse_designs('Sure! [{"a": 1}]') == [{"a": 1}]
    assert parse_designs("no json here") is None


def test_check_designs_rejects_invalid_and_duplicates():
    archive_keys = {design_key(d) for d in INITIAL}
    dup = {k: v for k, v in POOL["d01"].items() if k != "id"}
    ok, errors = check_designs([new_design(1), new_design(1), dup, {"react": "yes"}, "x"], archive_keys)
    assert len(ok) == 1 and len(errors) == 4


def test_meta_proposer_retries_for_missing_designs():
    replies = [json.dumps({"designs": [new_design(1), {"bad": True}]}),
               "not json",
               json.dumps({"designs": [new_design(2), new_design(3), new_design(4)]})]
    log = []
    llm = FakeLLM(replies)
    archive = [{"design": d, "score": 0.5, "generation": 0} for d in INITIAL]
    out = MetaProposer(llm, search_seed=1, log=log.append).propose(archive, 3, generation=1)
    assert len(out) == 3 and len(log) == 3
    assert log[0]["errors"] and "Problems with your reply" in llm.calls[1][-1]["content"]
    # the meta-agent sees configs + scores only, best first, no ids
    shown = visible_archive(archive)
    assert all(set(r) == {"planning", "react", "reflection", "memory", "validity_check", "strategy", "score"}
               for r in shown)


def test_meta_proposer_gives_up():
    with pytest.raises(RuntimeError):
        MetaProposer(FakeLLM(["nope"]), 1, max_attempts=2).propose([], 2, 1)


def test_random_proposer_unique():
    archive = [{"design": d, "score": 0, "generation": 0} for d in INITIAL]
    out = RandomProposer(random.Random(0)).propose(archive, 20, 1)
    keys = {design_key(d) for d in out} | {design_key(d) for d in INITIAL}
    assert len(keys) == 24


def test_search_loop_archive_hidden_and_resume(tmp_path):
    scored, hidden = [], []

    def scorer(d):
        scored.append(d["id"])
        return 0.9 if d["id"].endswith("g2-1") else 0.3

    def hidden_scorer(d):
        hidden.append(d["id"])
        return 0.0  # must not influence anything

    s = Search("sim", 1, RandomProposer(random.Random(1)), scorer, tmp_path, generations=2, per_gen=2,
               hidden_scorer=hidden_scorer, log=lambda m: None)
    res = s.run(INITIAL)
    assert len(res["archive"]) == 8 and res["final"]["design"]["id"] == "sim-s1-g2-1"
    assert scored == hidden  # every design also played in the real engine
    assert json.loads((tmp_path / "final_design.json").read_text())["id"] == "sim-s1-g2-1"
    assert (tmp_path / "archive_gen2.json").exists() and (tmp_path / "proposals_gen1.json").exists()
    scored.clear()
    Search("sim", 1, RandomProposer(random.Random(99)), scorer, tmp_path, 2, 2, log=lambda m: None).run(INITIAL)
    assert scored == []  # fully resumed from saved archives

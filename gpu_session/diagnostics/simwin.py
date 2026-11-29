import json, collections
steps=[json.loads(l) for l in open("runs/zz_livesmoke_a1/steps.jsonl")]
eps=[json.loads(l) for l in open("runs/zz_livesmoke_a1/episodes.jsonl")]
for e in eps: print(e["engine"], e["design_id"], e["seed"], "won", e["won"], e["end_reason"], e["steps_used"])
by=collections.defaultdict(list)
for s in steps: by[(s["engine"],s["design_id"],s["seed"])].append(s)
key=("sim","d01",1000)
k2=("real","d01",1000)
for k in (k2,key):
    print("\n########", k)
    for s in by[k][-4:]:
        print("--- step", s["step"], "action:", s["action"], "| won", s["won"], "done", s["done"])
        print(s["next_observation"][-400:])

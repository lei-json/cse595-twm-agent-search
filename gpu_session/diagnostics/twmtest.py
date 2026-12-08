import json, glob, sys, collections
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
from env.twm_env import initial_context, build_system_message
from env.common import GAMES_DIR
M = sys.argv[1]
c = OpenAI(base_url="http://localhost:8000/v1", api_key="x")
def ask(msgs, mt=512): return c.chat.completions.create(model=M, messages=msgs, temperature=0, top_p=1, max_tokens=mt).choices[0].message.content
d = json.load(open("data/word2world/textworld_test_173.json"))
convs, truths = [], []
for it in d:
    m = it["messages"]; n = len(m) - (len(m) % 2)
    for i in range(0, n, 2): convs.append(m[:i+2]); truths.append(m[i+2]["content"])
with ThreadPoolExecutor(48) as p: preds = list(p.map(lambda cv: ask(cv, 2000), convs))
acc = sum(p.strip() == t.strip() for p, t in zip(preds, truths)) / len(truths)
wins = [(p, t) for p, t in zip(preds, truths) if "[SUCCESS]" in t]
fp = sum("[SUCCESS]" in p for p, t in zip(preds, truths) if "[SUCCESS]" not in t)
print(f"{M}\n  validation EM accuracy: {acc:.3f} over {len(truths)} | win steps with [SUCCESS] predicted: {sum("[SUCCESS]" in p for p, _ in wins)}/{len(wins)} | false wins: {fp}")
steps, eps = [], []
for dd in glob.glob("runs/zz_livesmoke_*") + glob.glob("runs/pilot_google*"):
    try: steps += [json.loads(l) for l in open(dd+"/steps.jsonl")]; eps += [json.loads(l) for l in open(dd+"/episodes.jsonl")]
    except FileNotFoundError: pass
won = {e["attempt_id"] for e in eps if e["engine"]=="real" and e["won"]}
by = collections.defaultdict(list)
for s in steps:
    if s["attempt_id"] in won: by[s["attempt_id"]].append(s)
def case(aid):
    ss = sorted(by[aid], key=lambda s: s["step"]); raw, obj, adm = initial_context(GAMES_DIR, ss[0]["seed"])
    msgs = [{"role":"system","content":build_system_message(raw, adm)}]
    for s in ss[:-1]: msgs += [{"role":"user","content":s["action"]},{"role":"assistant","content":s["next_observation"]}]
    return "[SUCCESS]" in ask(msgs + [{"role":"user","content":ss[-1]["action"]}])
with ThreadPoolExecutor(16) as p: r = list(p.map(case, list(by)))
print(f"  our real winning games, teacher-forced: [SUCCESS] on {sum(r)}/{len(r)}")

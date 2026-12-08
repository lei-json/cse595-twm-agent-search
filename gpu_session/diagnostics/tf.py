import json, glob, collections
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
from env.twm_env import initial_context, build_system_message
from env.common import GAMES_DIR
c = OpenAI(base_url="http://localhost:8000/v1", api_key="x")
M = "X1AOX1A/WorldModel-Textworld-Qwen2.5-7B"
steps, eps = [], []
for d in glob.glob("runs/zz_livesmoke_*"):
    try:
        steps += [json.loads(l) for l in open(d+"/steps.jsonl")]
        eps += [json.loads(l) for l in open(d+"/episodes.jsonl")]
    except FileNotFoundError: pass
won = {e["attempt_id"] for e in eps if e["engine"]=="real" and e["won"]}
by = collections.defaultdict(list)
for s in steps:
    if s["attempt_id"] in won: by[s["attempt_id"]].append(s)
ctx = {}
def case(aid):
    ss = sorted(by[aid], key=lambda s: s["step"]); seed = ss[0]["seed"]
    raw, obj, adm = initial_context(GAMES_DIR, seed)
    msgs = [{"role":"system","content":build_system_message(raw, adm)}]
    for s in ss[:-1]:
        msgs += [{"role":"user","content":s["action"]},{"role":"assistant","content":s["next_observation"]}]
    msgs.append({"role":"user","content":ss[-1]["action"]})
    o = c.chat.completions.create(model=M, messages=msgs, temperature=0, top_p=1, max_tokens=512).choices[0].message.content
    return ss[-1]["action"], "[SUCCESS]" in o, o.strip().split("\n")[0][:70]
with ThreadPoolExecutor(16) as p: res = list(p.map(case, list(by)))
print("real winning games, teacher-forced through the TWM:", len(res), "| TWM says [SUCCESS]:", sum(r[1] for r in res))
for r in res[:12]: print(" ", r)

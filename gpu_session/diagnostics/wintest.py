import json
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
from env.twm_env import initial_context, build_system_message
from env.common import GAMES_DIR
c = OpenAI(base_url="http://localhost:8000/v1", api_key="x")
M = "X1AOX1A/WorldModel-Textworld-Qwen2.5-7B"
def ask(msgs): return c.chat.completions.create(model=M, messages=msgs, temperature=0, top_p=1, max_tokens=512).choices[0].message.content
# 1) validation: does the TWM predict [SUCCESS] where the truth has it?
d = json.load(open("data/word2world/textworld_test_173.json"))
cases = []
for it in d:
    m = it["messages"]
    for i in range(2, len(m), 2):
        if "[SUCCESS]" in m[i]["content"]: cases.append(m[:i])
with ThreadPoolExecutor(32) as p: outs = list(p.map(ask, cases))
print("validation win steps:", len(cases), "| TWM predicted [SUCCESS]:", sum("[SUCCESS]" in o for o in outs))
print("final actions used in dataset:", sorted({cv[-1]["content"].split()[0] for cv in cases}))
# 2) our game 1000: replay the real winning actions, with put->insert variants for the last one
steps = [json.loads(l) for l in open("runs/zz_livesmoke_a1/steps.jsonl")]
acts = [s["action"] for s in sorted([s for s in steps if s["engine"]=="real" and s["design_id"]=="d01" and s["seed"]==1000], key=lambda s: s["step"])]
raw, obj, adm = initial_context(GAMES_DIR, 1000)
msgs = [{"role":"system","content":build_system_message(raw, adm)}]
for a in acts[:-1]:
    msgs.append({"role":"user","content":a}); o = ask(msgs); msgs.append({"role":"assistant","content":o.split(" [SUCCESS]")[0]})
for last in [acts[-1], acts[-1].replace("put ", "insert ", 1)]:
    o = ask(msgs + [{"role":"user","content":last}])
    print(f"\nlast action {last!r} -> [SUCCESS] {"[SUCCESS]" in o}:\n   ", o.strip()[:300].replace("\n"," / "))

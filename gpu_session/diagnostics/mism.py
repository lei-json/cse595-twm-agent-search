import json, difflib, collections
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
c = OpenAI(base_url="http://localhost:8000/v1", api_key="x")
data = json.load(open("data/word2world/textworld_test_173.json"))[:40]
convs, truths, steps = [], [], []
for item in data:
    m = item["messages"]; n = len(m) - (len(m) % 2)
    for i in range(0, n, 2):
        convs.append(m[:i+2]); truths.append(m[i+2]["content"]); steps.append(i//2+1)
def pred(cv):
    r = c.chat.completions.create(model="X1AOX1A/WorldModel-Textworld-Qwen2.5-7B", messages=cv, temperature=0, top_p=1, max_tokens=2000)
    return r.choices[0].message.content, r.choices[0].finish_reason
with ThreadPoolExecutor(32) as p: out = list(p.map(pred, convs))
bad = [(s, cv[-1]["content"], t, o) for s, cv, t, (o, f) in zip(steps, convs, truths, out) if o.strip() != t.strip()]
print("roles:", [x["role"] for x in data[0]["messages"][:4]], "| n", len(convs), "acc", 1 - len(bad)/len(convs))
print("finish reasons:", collections.Counter(f for _, f in out))
print("actions in mismatches:", collections.Counter(a.split()[0] for _, a, _, _ in bad).most_common(8))
for s, a, t, o in bad[:6]:
    print("\n=== step", s, "action:", a)
    for l in difflib.unified_diff(t.strip().splitlines(), o.strip().splitlines(), "truth", "pred", lineterm="", n=0): print("   ", l[:160])

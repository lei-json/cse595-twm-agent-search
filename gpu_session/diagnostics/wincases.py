import json
from openai import OpenAI
c = OpenAI(base_url="http://localhost:8000/v1", api_key="x")
M = "X1AOX1A/WorldModel-Textworld-Qwen2.5-7B"
d = json.load(open("data/word2world/textworld_test_173.json"))
n = 0
for it in d:
    m = it["messages"]
    for i in range(2, len(m), 2):
        if "[SUCCESS]" in m[i]["content"]:
            r = c.chat.completions.create(model=M, messages=m[:i], temperature=0, top_p=1, max_tokens=512)
            o = r.choices[0].message.content
            print("=== action:", m[i-1]["content"], "| finish:", r.choices[0].finish_reason, "| prompt_tokens", r.usage.prompt_tokens)
            print("TRUTH:", repr(m[i]["content"][-160:]))
            print("PRED :", repr(o[-160:]))
            n += 1
    if n >= 4: break
tok = c.completions.create(model=M, prompt="x", max_tokens=1) if False else None

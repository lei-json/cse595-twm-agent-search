import json, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
import textworld, textworld.gym
from openai import OpenAI
from env.twm_env import build_system_message
M = sys.argv[1]; c = OpenAI(base_url="http://localhost:8000/v1", api_key="x")
def ask(msgs): return c.chat.completions.create(model=M, messages=msgs, temperature=0, top_p=1, max_tokens=512).choices[0].message.content
games = []
for rewards in ("balanced", "dense"):
    for seed in range(5000, 5005):
        out = f"/tmp/twsimple/{rewards}_{seed}.z8"
        if not glob.glob(out):
            subprocess.run(["tw-make", "tw-simple", "--rewards", rewards, "--goal", "detailed", "--seed", str(seed), "--output", out, "-f", "--silent"], check=True)
        games.append(out)
import threading
LOCK = threading.Lock()
def real_play(path):
    infos = textworld.EnvInfos(objective=True, admissible_commands=True, policy_commands=True, max_score=True)
    env = textworld.gym.make(textworld.gym.register_game(path, request_infos=infos, asynchronous=False))
    raw, info = env.reset(); walk = list(info["policy_commands"]); adm = info["admissible_commands"]
    sysm = build_system_message(raw, adm)
    real = []
    for a in walk:
        o, s, done, inf = env.step(a); real.append((a, o, inf.get("won")))
    env.close()
    return path, walk, real, sysm, info["max_score"]
def play(args):
    path, walk, real, sysm, maxs = args
    tf = [{"role":"system","content":sysm}]
    for a, o, _ in real[:-1]: tf += [{"role":"user","content":a},{"role":"assistant","content":o}]
    tf_win = "[SUCCESS]" in ask(tf + [{"role":"user","content":real[-1][0]}])
    fr = [{"role":"system","content":sysm}]; fr_win = False
    for a, _, _ in real:
        o = ask(fr + [{"role":"user","content":a}]); fr += [{"role":"user","content":a},{"role":"assistant","content":o.split(" [SUCCESS]")[0]}]
        if "[SUCCESS]" in o: fr_win = True; break
    return path.split("/")[-1], len(walk), real[-1][2], maxs, tf_win, fr_win
played = [real_play(g) for g in games]
with ThreadPoolExecutor(10) as p: res = list(p.map(play, played))
print(M)
for r in res: print("  %-18s walkthrough=%2d real_won=%s max_score=%s | teacher-forced win=%s | free-run win=%s" % r)
print("  TOTAL teacher-forced %d/%d, free-run %d/%d" % (sum(r[4] for r in res), len(res), sum(r[5] for r in res), len(res)))

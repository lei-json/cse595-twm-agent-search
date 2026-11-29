# Speaker notes: 5-minute talk (7 slides, about 630 words, about 4.5 min at 140 wpm)

The same notes are embedded in `TEAM-ID-slides.pptx` and show in PowerPoint's Presenter View.

## Slide 1: Can Text World Models Reliably Guide Automated Agent Design?

[0:00-0:15] Hi, we are Team TEAM-ID. Our project asks whether text world models, which are LLMs that simulate a game, can be trusted to choose AI agents for us.

## Slide 2: The problem: can a simulator score agents for us?

[0:15-0:55] Automated agent design, like ADAS, searches over agent designs: prompts, reasoning modules, memory. The catch is that every candidate has to be run to be scored, which is slow and sometimes unsafe. A text world model is an LLM trained to predict the next screen of a game, so we could score candidates in simulation instead. But when a search keeps picking the highest simulated score, three things can go wrong. The simulator can simply be wrong. The best of many noisy scores is optimistic by luck. And the search can drift to behaviour the simulator never saw. Our question is which of these dominates.

## Slide 3: Related work: what is new here

[0:55-1:25] Prior agent-search methods, ADAS, AFlow and AgentSquare, all score candidates in the real environment. Word2World, which released the simulator we use, measures how accurately it predicts the next state and whether it helps agents. The optimizer's curse and reward-model over-optimization tell us that selection itself inflates scores. What is new is testing the simulator as the selection signal, with a real outcome paired with every simulated score.

## Slide 4: Method: same agents, same games, two engines

[1:25-2:10] We built twelve agent designs on one backbone, Gemma 4 12B, by switching five modules (planning, ReAct, reflection, memory and a validity check) plus a strategy prompt. Every design plays the same TextWorld games twice: in the real engine, which gives the ground-truth win flag, and in Word2World's Qwen 7B text world model. Because the games are identical, every simulated outcome has a real twin. Four angles then isolate the error sources: ranking a fixed pool, best-of-N selection, an archive search with simulator, real and random arms, and a failure analysis. In total, about seventeen hundred games on one A100.

## Slide 5: Result 1: the simulator ranks agents backwards

[2:10-2:55] First result: the simulator ranks agents backwards. Each dot is one design. Every one sits far above the diagonal: 56 percent simulated success against 11 percent real, a 45-point gap. The rank correlation is negative, minus 0.41, and minus 0.55 when we pool 30 games per design. Game by game, only 11 percent of simulated wins are real wins, which carries essentially no information. And a second checkpoint that reproduces the paper's accuracy is even more optimistic, at 61 points. Better next-step accuracy does not give a better evaluator.

## Slide 6: Result 2: luck is small, simulator error dominates

[2:55-3:45] Next: how much of this is luck, and how much is the simulator? When we pick the simulator's best of N designs and replay it on new simulated games, it drops by up to 20 points. That is the optimizer's curse, about the size theory predicts. But when we play those same games for real, it drops another 38 to 44 points. Simulator error is two to three times larger than luck. Then the search: the simulator-guided arm climbs to 80 percent in simulation, while the same design wins 7 percent of real games. On 50 held-out games it beats plain ReAct by just 2 points, which is not significant, and it costs almost twice the calls.

## Slide 7: Why: the simulator imagines a different game

[3:45-4:45] Why does this happen? The simulator never sees the hidden game state, so it invents it. In 345 of 360 games the very first step already differs, because it makes up what is inside a container. The lock-and-key part of the task disappears completely, and it rewards plausible endings such as putting the food on the barbecue, which never won in the real game. When we replayed 50 simulated-only wins, 48 reproduced. The take-home: evaluation error, present before any search, is the main risk. Selection luck is secondary, and we saw no drift in three generations. All experiments and the report are done. What remains is hand-checking the error-bin labels, and optionally more search seeds and ALFWorld. Thank you.

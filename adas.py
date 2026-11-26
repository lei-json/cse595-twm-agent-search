import json
import random

class ADAS:
    
    def __init__(self, agent_llm, optimizer_llm, base_design_config, real_env, game_runner, twm_simulator, strategy_prompts, max_strategy_chars, num_search_seeds = 3, num_generations = 5, num_designs_per_gen = 4, num_games_per_design = 30, ):
        self.agent_llm = agent_llm 
        self.base_design_config = base_design_config
        self.optimizer_llm = optimizer_llm 
        self.num_search_seeds = num_search_seeds
        self.num_generations = num_generations
        self.num_designs_per_gen = num_designs_per_gen
        self.num_games_per_design = num_games_per_design
        self.strategy_prompts = [strategy_prompt for strategy_prompt in strategy_prompts if len(strategy_prompt) <= max_strategy_chars]
        self.twm_simulator = twm_simulator
        self.game_runner = game_runner
        self.real_env = real_env
        self.max_strategy_chars = max_strategy_chars

    

    def eval_single_game(self, design_config, game_seed, twm_simulator=None):
        real_result = self.game_runner(self.real_env, self.agent_llm, design_config, game_seed)
        sim_result = self.game_runner(twm_simulator, self.agent_llm, design_config, game_seed) if twm_simulator else None
        #real result should contain success, turns taken, agent_calls, agent tokens, twm_calls, twm_tokens, wall clock duration
        #sim result should contain success, turns taken, agent_calls, agent tokens, twm_calls, twm_tokens, wall clock duration
        return sim_result, real_result

    def _aggregate_metrics(self, results):
        if not results:
            return {}

        n = len(results)
        sum_keys = (
            "turns_taken",
            "agent_calls",
            "agent_tokens",
            "twm_calls",
            "twm_tokens",
            "wall_clock_duration",
        )
        totals = {k: 0 for k in sum_keys}
        successes = 0

        for r in results:
            successes += int(r["success"])
            for k in sum_keys:
                totals[k] += r[k]

        return {
            "win_rate": successes / n,
            "avg_turns": totals["turns_taken"] / n,
            "total_agent_calls": totals["agent_calls"],
            "total_agent_tokens": totals["agent_tokens"],
            "total_twm_calls": totals["twm_calls"],
            "total_twm_tokens": totals["twm_tokens"],
            "total_duration_sec": totals["wall_clock_duration"],
            "per_game_results": results,
        }

    def eval_single_design(self, design_config, game_seeds, twm_simulator = None ):
        sim_results = []
        real_results = []
        for i in range(len(game_seeds)):
            sim_result, real_result = self.eval_single_game(design_config, game_seeds[i], twm_simulator)
            sim_results.append(sim_result)
            real_results.append(real_result)
        sim_metrics = self._aggregate_metrics(sim_results) if twm_simulator else None
        real_metrics = self._aggregate_metrics(real_results)

        return sim_metrics, real_metrics

    def eval_generation(self, design_configs, game_seeds, twm_simulator = None):
        gen_results = []
        for design in design_configs:
            sim_metrics, real_metrics =  self.eval_single_design(design, game_seeds, twm_simulator)
            gen_results.append([design, sim_metrics, real_metrics])
        return gen_results

    def build_optimizer_prompt(self,design_configs_and_results):
        design_configs_and_results_text = json.dumps(design_configs_and_results, indent =2)
        return [
            {
                "role": "system",
                    "content": (
                        "You are an automated agent designer for TextWorld quests.\n"
                        "Analyze past agent configs and scores, then propose improved candidate configs.\n"
                        "Respond with ONLY valid JSON and no markdown fences or extra text.\n"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Archive of evaluated designs so far:\n{design_configs_and_results_text}\n\n"
                        f"Propose exactly {self.num_designs_per_gen} new designs aimed at maximizing win_rate.\n"
                        f"All {self.num_designs_per_gen} designs must be distinct from each other and different from every design already in the archive (change at least one boolean switch or substantially revise strategy_prompt).\n"
                        f"Each design must be a JSON object with:\n"
                        f'- "initial_planning": true or false\n'
                        f'- "react_reasoning": true or false\n'
                        f'- "reflection_on_failure": true or false\n'
                        f'- "compact_memory": true or false\n'
                        f'- "action_validity_check": true or false\n'
                        f'- "strategy_prompt": short string (<= {self.max_strategy_chars} characters)\n\n'
                        f'Return JSON matching: {{"designs": [ ... {self.num_designs_per_gen} objects ...]}}'
                ),
            },
        ]

    def validate_llm_design(self, proposed_design_configs):
        if not isinstance(proposed_design_configs, list) or len(proposed_design_configs) != self.num_designs_per_gen:
            return False
        for proposed_design in proposed_design_configs:
            if not isinstance(proposed_design, dict) or len(proposed_design) != 6:
                return False
            for key, _ in self.base_design_config.items():
                if key == "strategy_prompt":
                    continue
                if key not in proposed_design or not isinstance(proposed_design[key], bool):
                    return False
            if "strategy_prompt" not in proposed_design or not isinstance(proposed_design["strategy_prompt"],str) or len(proposed_design["strategy_prompt"]) > self.max_strategy_chars:
                return False
        return True

    def process_llm_cost(self, accum_cost_log, cost_log):
        keys = ["calls", "prompt_tokens", "completion_tokens", "total_tokens", "wall_clock_duration"]
        for key in keys:
            accum_cost_log[key] += cost_log[key]

    def _parse_designs(self, raw_reply):
        if not isinstance(raw_reply,str):
            return None
        start = raw_reply.find("{")
        end = raw_reply.rfind("}")
        if (start == -1 or end <= start):
            return None
        try:
            parsed = json.loads(raw_reply[start : end + 1])
        except json.JSONDecodeError:
            return None
        return parsed.get("designs") if isinstance(parsed, dict) else None
    
    def propose_next_generation(self, design_configs_and_results, search_seed, gen_idx, num_attempts=3):
        #filtered_archive of results 
        user_prompt = self.build_optimizer_prompt(design_configs_and_results)
        proposed_design_configs = None
        optimizer_cost_totals = {"calls": 0, "prompt_tokens":0, "completion_tokens":0, "total_tokens":0, "wall_clock_duration":0}
        while (num_attempts > 0 and not self.validate_llm_design(proposed_design_configs)):      
            reply_text, optimizer_cost_log = self.optimizer_llm(user_prompt, search_seed * 1000 + gen_idx * 100 + num_attempts)
            proposed_design_configs = self._parse_designs(reply_text)
            self.process_llm_cost(optimizer_cost_totals, optimizer_cost_log)
            num_attempts -= 1
        if (self.validate_llm_design(proposed_design_configs)):
            return proposed_design_configs,optimizer_cost_totals 
        else:
            raise ValueError("optimizer llm failed to propose valid design configs")

    def sample_random_config(self, rng):
        random_config = {}
        for key, _ in self.base_design_config.items():
            if key == "strategy_prompt":
                continue
            random_config[key] = rng.choice([True,False])
        random_config["strategy_prompt"] = rng.choice(self.strategy_prompts) 
        return random_config

    def _build_visible_archive(self, gen_archive, twm_simulator):
        design_configs_and_results = []
        for gen_results, _ in gen_archive:
            for design, sim_metrics, real_metrics in gen_results:
                win_rate = sim_metrics["win_rate"] if twm_simulator else real_metrics["win_rate"]
                avg_turns = sim_metrics["avg_turns"] if twm_simulator else real_metrics["avg_turns"]
                design_configs_and_results.append(
                    {"design": design,
                    "win_rate" : win_rate,
                    "avg_turns" : avg_turns,
                    })
        return design_configs_and_results

    def run_generations(self, design_configs, search_game_seeds, search_seed, rng, is_random_arm=False, twm_simulator = None):
        gen_archive = []
        optimizer_cost_log = {"calls": 0, "prompt_tokens":0, "completion_tokens":0, "total_tokens":0, "wall_clock_duration":0}
        for i in range(self.num_generations):
            gen_results = self.eval_generation(design_configs, search_game_seeds, twm_simulator)
            gen_archive.append([gen_results, optimizer_cost_log])
            if i != self.num_generations - 1:
                if is_random_arm is False:
                    visible_entries = self._build_visible_archive(gen_archive , twm_simulator)
                    design_configs, optimizer_cost_log = self.propose_next_generation(visible_entries, search_seed, i)
                else:
                    design_configs = [self.sample_random_config(rng) for  _ in range(self.num_designs_per_gen)]
        return gen_archive

    def run_arm_across_seeds(self, search_game_seeds, is_random_arm=False, twm_simulator = None):
        best_configs = []
        seed_archives = []
        for search_seed in range(self.num_search_seeds):
            rng = random.Random(search_seed)
            design_configs = [self.sample_random_config(rng) for _ in range(self.num_designs_per_gen)]
            gen_archive = self.run_generations(design_configs, search_game_seeds, search_seed, rng, is_random_arm=is_random_arm, twm_simulator = twm_simulator )
            visible_entries = self._build_visible_archive(gen_archive , twm_simulator)
            best_entry = max(visible_entries, key = lambda x : (x["win_rate"], -x["avg_turns"]))
            best_configs.append(best_entry["design"])
            seed_archives.append(gen_archive)
        return best_configs, seed_archives

    def run_arms(self, search_game_seeds):
        arm_specs = {
            "real" : (False, None),
            "simulated": (False, self.twm_simulator),
            "random": (True, None),
        }
        results = {}
        for arm_name, (is_random, simulator) in arm_specs.items():
            best_configs, seed_archives = self.run_arm_across_seeds(search_game_seeds, is_random_arm = is_random, twm_simulator= simulator)
            results[arm_name] = {
                "best_configs" : best_configs,
                "archives": seed_archives,
            }

        return results

    
    def run_rq3_experiment(self, heldout_test_seeds, search_game_seeds, react_baseline_config=None):
        if not set(search_game_seeds).isdisjoint(heldout_test_seeds):
            raise ValueError("seeds are not disjoint")
        #some numpy operation
        arm_results = self.run_arms(search_game_seeds)
        heldout_results = {}
        best_configs = {}
        all_arm_archives = {}
        for arm_name, arm_data in arm_results.items():
            best_configs[arm_name] = arm_data["best_configs"]
            all_arm_archives[arm_name] = arm_data["archives"]
            heldout_results[arm_name] = []
            for config in arm_data["best_configs"]:
                _, heldout_real_metrics = self.eval_single_design(config, heldout_test_seeds, twm_simulator=None)
                heldout_results[arm_name].append({"config": config ,"heldout_real_metrics" : heldout_real_metrics})
        
        if react_baseline_config is not None:
            _ , baseline_real_metrics = self.eval_single_design(react_baseline_config, heldout_test_seeds, twm_simulator=None)
        else:
            baseline_real_metrics = None

        
        return {"heldout_results" : heldout_results, "best_configs" : best_configs, "all_arm_archives": all_arm_archives, "baseline_real_metrics" :baseline_real_metrics}










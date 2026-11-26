import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

class HFOptimizerLLM:

    def __init__(self, model_id, temperature =0.7, max_new_tokens=1024):
        self.tokenizer = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype ="auto", device_map = "auto",)
        self.temperature = temperature
        self.max_new_tokens= max_new_tokens

    def __call__(self, messages, seed= None):
        start = time.perf_counter()

        prompt_text = self.tokenizer.apply_chat_template(messages, tokenize=False,add_generation_prompt=True)
        inputs = self.tokenizer(prompt_text, return_tensors = "pt").to(self.model.device)
        prompt_tokens = inputs["input_ids"].shape[1]

        if seed is not None:
            torch.manual_seed(seed)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs, 
                max_new_tokens = self.max_new_tokens, 
                do_sample = self.temperature > 0, 
                temperature = self.temperature if self.temperature > 0 else None,
            )
        new_tokens = outputs[0][prompt_tokens:]
        completion_tokens = new_tokens.shape[0]
        reply_text = self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        cost_log = {
            "calls" :1,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
            "wall_clock_duration": time.perf_counter() - start,
        }
        return reply_text, cost_log


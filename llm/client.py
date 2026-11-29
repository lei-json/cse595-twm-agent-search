"""The single LLM client (Step 0, item 4): OpenAI-compatible chat with a configurable base_url,
so the same code talks to Ollama (localhost:11434/v1), vLLM (localhost:8000/v1), OpenRouter and Groq.

Three roles, each configured from CLI flags or environment variables:
  AGENT_*  agent backbone (Gemma 4 12B / gpt-oss-20b; never a Qwen model in real runs)
  TWM_*    the simulator, X1AOX1A/WorldModel-Textworld-Qwen2.5-7B served by vLLM
  META_*   the Angle-3 meta-agent (gpt-oss-120b, free tier on OpenRouter; Groq / Gemini Flash also work)
with suffixes _MODEL, _BASE_URL, _API_KEY, _EXTRA_BODY (JSON, e.g. '{"reasoning_effort": "low"}').
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from dataclasses import dataclass, field

DEFAULTS = {
    "AGENT": {"model": "gemma4:12b", "base_url": "http://localhost:11434/v1"},
    "TWM": {"model": "X1AOX1A/WorldModel-Textworld-Qwen2.5-7B", "base_url": "http://localhost:8000/v1"},
    "META": {"model": "openai/gpt-oss-120b:free", "base_url": "https://openrouter.ai/api/v1"},
}
_THINK = re.compile(r"<think>.*?</think>", re.DOTALL)


@dataclass
class ChatResult:
    text: str
    tokens_in: int = 0
    tokens_out: int = 0
    latency_s: float = 0.0


@dataclass
class LLMConfig:
    model: str
    base_url: str
    api_key: str = "EMPTY"
    temperature: float = 0.0
    max_tokens: int = 512
    extra_body: dict = field(default_factory=dict)
    timeout_s: float = 300.0
    max_retries: int = 5

    @classmethod
    def from_env(cls, role: str, **overrides) -> "LLMConfig":
        role = role.upper()
        d = DEFAULTS.get(role, {})
        env = lambda k: os.environ.get(f"{role}_{k}")  # noqa: E731
        meta_key = (os.environ.get("OPENROUTER_API_KEY") or os.environ.get("GROQ_API_KEY")) if role == "META" else None
        api_key = env("API_KEY") or meta_key or "EMPTY"
        cfg = cls(
            model=env("MODEL") or d.get("model", ""),
            base_url=env("BASE_URL") or d.get("base_url", ""),
            api_key=api_key,
            extra_body=json.loads(env("EXTRA_BODY") or "{}"),
        )
        for k, v in overrides.items():
            if v is not None:
                setattr(cfg, k, v)
        return cfg

    def describe(self) -> dict:
        return {"model": self.model, "base_url": self.base_url, "temperature": self.temperature,
                "max_tokens": self.max_tokens, "extra_body": self.extra_body}


class LLM:
    """`llm.chat(messages, ...) -> ChatResult`. Counts calls and tokens in `self.stats`."""

    def __init__(self, config: LLMConfig):
        from openai import OpenAI

        self.config = config
        self.client = OpenAI(base_url=config.base_url, api_key=config.api_key, timeout=config.timeout_s,
                             max_retries=0)
        self.stats = {"calls": 0, "tokens_in": 0, "tokens_out": 0}
        self._stats_lock = threading.Lock()  # one client is shared by every worker thread (the OpenAI client is thread-safe)

    @property
    def model(self) -> str:
        return self.config.model

    def chat(self, messages: list[dict], temperature: float | None = None, max_tokens: int | None = None,
             seed: int | None = None, stop: list[str] | None = None) -> ChatResult:
        import openai

        kwargs = dict(
            model=self.config.model,
            messages=messages,
            temperature=self.config.temperature if temperature is None else temperature,
            max_tokens=max_tokens or self.config.max_tokens,
        )
        if kwargs["temperature"] == 0:
            kwargs["top_p"] = 1
        if seed is not None:
            kwargs["seed"] = seed
        if stop:
            kwargs["stop"] = stop
        if self.config.extra_body:
            kwargs["extra_body"] = self.config.extra_body

        delay = 2.0
        for attempt in range(self.config.max_retries + 1):
            t0 = time.perf_counter()
            try:
                resp = self.client.chat.completions.create(**kwargs)
                break
            except (openai.APIConnectionError, openai.RateLimitError, openai.APITimeoutError,
                    openai.InternalServerError) as e:
                if attempt == self.config.max_retries:
                    raise
                time.sleep(delay)
                delay = min(delay * 2, 60)
        latency = time.perf_counter() - t0
        text = _THINK.sub("", resp.choices[0].message.content or "").strip()
        usage = resp.usage
        res = ChatResult(text, getattr(usage, "prompt_tokens", 0) or 0, getattr(usage, "completion_tokens", 0) or 0,
                         latency)
        with self._stats_lock:
            self.stats["calls"] += 1
            self.stats["tokens_in"] += res.tokens_in
            self.stats["tokens_out"] += res.tokens_out
        return res


def chat(model: str, messages: list[dict], temperature: float = 0.0, max_tokens: int = 512,
         base_url: str = DEFAULTS["AGENT"]["base_url"], api_key: str = "EMPTY") -> str:
    """The functional form named in the Execution Plan."""
    return LLM(LLMConfig(model=model, base_url=base_url, api_key=api_key, temperature=temperature,
                         max_tokens=max_tokens)).chat(messages).text


def build_llm(role: str, model: str | None = None, base_url: str | None = None, **overrides) -> LLM:
    return LLM(LLMConfig.from_env(role, model=model, base_url=base_url, **overrides))

"""A drop-in fake for llm.client.LLM, for tests and offline pipeline checks."""

from __future__ import annotations

from typing import Callable

from llm.client import ChatResult


class FakeLLM:
    """`responder(messages) -> str`, or a list of strings returned in order (last one repeats)."""

    def __init__(self, responder: Callable[[list[dict]], str] | list[str], model: str = "fake"):
        self.responder = responder
        self.model = model
        self.calls: list[list[dict]] = []
        self.stats = {"calls": 0, "tokens_in": 0, "tokens_out": 0}

    def chat(self, messages, temperature=None, max_tokens=None, seed=None, stop=None) -> ChatResult:
        self.calls.append([dict(m) for m in messages])
        if callable(self.responder):
            text = self.responder(messages)
        else:
            i = min(len(self.calls) - 1, len(self.responder) - 1)
            text = self.responder[i]
        tin = sum(len(m["content"].split()) for m in messages)
        tout = len(text.split())
        self.stats["calls"] += 1
        self.stats["tokens_in"] += tin
        self.stats["tokens_out"] += tout
        return ChatResult(text, tin, tout, 0.0)

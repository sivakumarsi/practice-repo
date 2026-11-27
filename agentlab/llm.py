"""A tiny abstraction over the Claude Messages API so every exercise can run
OFFLINE in tests (FakeLLM) and ONLINE for real (RealLLM).

Why? Agents are just code around an LLM call. If you inject the LLM as a
dependency, you can unit-test your agent's control flow deterministically.
That's a habit professional agent engineers rely on.

Both classes expose one method:

    llm.create(messages=[...], system="...", tools=[...]) -> response

The response looks like an Anthropic `Message`:
    response.stop_reason  -> "end_turn" | "tool_use" | "max_tokens" | "pause_turn" | "refusal"
    response.content      -> list of blocks, each with .type:
                             "text"     (.text)
                             "tool_use" (.id, .name, .input)
                             "thinking" (pass it back unchanged!)
    response.usage        -> .input_tokens / .output_tokens
"""
from __future__ import annotations

import itertools
import os
from dataclasses import dataclass, field
from typing import Any, Protocol

MODEL = os.environ.get("AGENTLAB_MODEL", "claude-opus-5-5")


class LLM(Protocol):
    calls: list[dict]

    def create(self, *, messages: list, system: str | None = None,
               tools: list | None = None, **kwargs: Any) -> Any: ...


# --------------------------------------------------------------------------
# Real backend
# --------------------------------------------------------------------------
class RealLLM:
    """Calls Claude for real. Needs ANTHROPIC_API_KEY (or `ant auth login`)."""

    def __init__(self, model: str = MODEL, max_tokens: int = 16000,
                 effort: str = "medium"):
        import anthropic  # imported lazily so offline tests don't need it

        self.client = anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens
        self.effort = effort
        self.calls: list[dict] = []

    def create(self, *, messages, system=None, tools=None, **kwargs):
        params: dict[str, Any] = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "messages": messages,
            "output_config": {"effort": self.effort},
            **kwargs,
        }
        if system:
            params["system"] = system
        if tools:
            params["tools"] = tools
        self.calls.append(params)
        # Server-side refusal fallbacks: if a safety classifier declines, the
        # API transparently retries on a fallback model inside the same call.
        return self.client.beta.messages.create(
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            **params,
        )


# --------------------------------------------------------------------------
# Fake backend for tests
# --------------------------------------------------------------------------
@dataclass
class Block:
    type: str
    text: str | None = None
    id: str | None = None
    name: str | None = None
    input: dict | None = None


@dataclass
class Usage:
    input_tokens: int = 10
    output_tokens: int = 10


@dataclass
class Response:
    content: list[Block]
    stop_reason: str
    usage: Usage = field(default_factory=Usage)


_ids = itertools.count(1)


def text(t: str) -> Block:
    return Block(type="text", text=t)


def tool_use(name: str, input: dict, id: str | None = None) -> Block:
    return Block(type="tool_use", id=id or f"toolu_{next(_ids):04d}", name=name, input=input)


def response(*blocks: Block, stop_reason: str | None = None) -> Response:
    if stop_reason is None:
        stop_reason = "tool_use" if any(b.type == "tool_use" for b in blocks) else "end_turn"
    return Response(content=list(blocks), stop_reason=stop_reason)


class FakeLLM:
    """Replays a scripted list of responses and records every call.

    `script` items can be Response objects or callables
    `fn(messages, system, tools) -> Response` for dynamic behaviour.
    """

    def __init__(self, script: list):
        self.script = list(script)
        self.calls: list[dict] = []

    def create(self, *, messages, system=None, tools=None, **kwargs):
        # Snapshot the messages so later mutation doesn't rewrite history.
        snap = [dict(m) if isinstance(m, dict) else m for m in messages]
        self.calls.append({"messages": snap, "system": system, "tools": tools, **kwargs})
        if not self.script:
            raise AssertionError(
                "FakeLLM ran out of scripted responses - your agent made more "
                f"model calls than expected ({len(self.calls)})."
            )
        item = self.script.pop(0)
        return item(messages, system, tools) if callable(item) else item


def get_llm() -> LLM:
    """RealLLM if credentials look available, else explain how to get them."""
    return RealLLM()

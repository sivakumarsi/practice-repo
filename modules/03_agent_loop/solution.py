"""Module 03 reference solution."""
from dataclasses import dataclass, field
from typing import Callable

from agentlab.llm import LLM


@dataclass
class AgentResult:
    text: str
    stop: str
    turns: int
    messages: list = field(default_factory=list)


def _text(response) -> str:
    return "\n".join(b.text for b in response.content if b.type == "text")


def run_agent(
    llm: LLM,
    task: str,
    tools: list[dict],
    run_tool: Callable[[str, dict], str],
    system: str = "You are a capable agent. Use tools when helpful.",
    max_turns: int = 10,
    trace: Callable[[str], None] = lambda s: None,
) -> AgentResult:
    messages: list = [{"role": "user", "content": task}]

    for turn in range(1, max_turns + 1):
        response = llm.create(messages=messages, system=system, tools=tools)
        messages.append({"role": "assistant", "content": response.content})
        reason = response.stop_reason

        if reason == "end_turn":
            return AgentResult(_text(response), "end_turn", turn, messages)

        if reason in ("max_tokens", "refusal"):
            trace(f"[stopped: {reason}]")
            return AgentResult(_text(response), reason, turn, messages)

        if reason == "pause_turn":
            continue  # server tool wants another round; resend as-is

        if reason == "tool_use":
            results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                trace(f"→ {block.name}({block.input})")
                try:
                    out = run_tool(block.name, block.input)
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": out})
                    trace(f"  ← {out[:200]}")
                except Exception as e:
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": f"Error: {e}", "is_error": True})
                    trace(f"  ✗ {e}")
            messages.append({"role": "user", "content": results})  # ONE message
            continue

        raise RuntimeError(f"unexpected stop_reason: {reason}")

    return AgentResult("", "max_turns", max_turns, messages)


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parents[1] / "02_tools"))
    from solution import TOOLS, run_tool
    from agentlab.llm import RealLLM

    task = " ".join(sys.argv[1:]) or "What is 17.5% of 2340?"
    result = run_agent(RealLLM(), task, TOOLS, run_tool, trace=print)
    print(f"\n[{result.stop} after {result.turns} turns]\n{result.text}")

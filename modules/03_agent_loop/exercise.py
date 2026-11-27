"""Module 03 exercise: write the agent loop."""
from dataclasses import dataclass, field
from typing import Callable

from agentlab.llm import LLM


@dataclass
class AgentResult:
    text: str               # final answer text ("" if none)
    stop: str               # "end_turn" | "max_tokens" | "refusal" | "max_turns"
    turns: int              # number of model calls made
    messages: list = field(default_factory=list)  # full transcript


def run_agent(
    llm: LLM,
    task: str,
    tools: list[dict],
    run_tool: Callable[[str, dict], str],
    system: str = "You are a capable agent. Use tools when helpful.",
    max_turns: int = 10,
    trace: Callable[[str], None] = lambda s: None,
) -> AgentResult:
    """The loop. Requirements (each one has a test):

    - Start with messages = [{"role": "user", "content": task}].
    - Each turn: response = llm.create(messages=..., system=..., tools=...),
      then append {"role": "assistant", "content": response.content}.
    - stop_reason "end_turn"   -> return the text, stop="end_turn".
    - stop_reason "tool_use"   -> run EVERY tool_use block via run_tool; append ONE
      user message with all tool_result blocks. Exceptions become is_error results.
    - stop_reason "pause_turn" -> just loop again (assistant turn already appended).
    - stop_reason "max_tokens" or "refusal" -> stop immediately with that reason;
      do NOT run any tools from a truncated/refused response.
    - After max_turns model calls without finishing -> stop="max_turns".
    - Call trace(...) with something readable for each tool call (any format).
    """
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parents[1] / "02_tools"))
    from solution import TOOLS, run_tool  # reuse module 02's tools
    from agentlab.llm import RealLLM

    task = " ".join(sys.argv[1:]) or "What is 17.5% of 2340?"
    result = run_agent(RealLLM(), task, TOOLS, run_tool, trace=print)
    print(f"\n[{result.stop} after {result.turns} turns]\n{result.text}")
